"""LangGraph-based agentic workflow for PDF processing."""

from typing import Annotated, Any, Literal, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from pathlib import Path
from rich.console import Console

from src.config import settings
from src.document_converter import DoclingConverter
from src.pdf_processor import extract_pdf_pages, get_pdf_metadata

console = Console()


class ProcessingState(TypedDict):
    """State for the PDF processing workflow."""

    # Input
    pdf_path: str
    output_dir: str

    # Metadata
    metadata: dict[str, Any]
    page_count: int

    # Processing steps
    pages_extracted: bool
    conversion_complete: bool
    output_saved: bool

    # Results
    extracted_pages: list[str]
    conversion_result: dict[str, Any]
    saved_files: dict[str, str]

    # Messages for agent communication
    messages: Annotated[list[BaseMessage], add_messages]

    # Error handling
    errors: list[str]
    status: str


class PDFProcessingWorkflow:
    """LangGraph-based workflow for intelligent PDF processing."""

    def __init__(self) -> None:
        """Initialize the PDF processing workflow."""
        self.converter = DoclingConverter(use_vlm=True)
        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow.

        Returns:
            Configured StateGraph instance
        """
        # Create the graph
        workflow = StateGraph(ProcessingState)

        # Add nodes
        workflow.add_node("analyze_pdf", self._analyze_pdf)
        workflow.add_node("prepare_processing", self._prepare_processing)
        workflow.add_node("convert_document", self._convert_document)
        workflow.add_node("save_outputs", self._save_outputs)
        workflow.add_node("handle_error", self._handle_error)

        # Set entry point
        workflow.set_entry_point("analyze_pdf")

        # Add edges
        workflow.add_conditional_edges(
            "analyze_pdf",
            self._should_continue_after_analysis,
            {
                "prepare": "prepare_processing",
                "error": "handle_error",
            },
        )

        workflow.add_conditional_edges(
            "prepare_processing",
            self._should_continue_after_preparation,
            {
                "convert": "convert_document",
                "error": "handle_error",
            },
        )

        workflow.add_conditional_edges(
            "convert_document",
            self._should_continue_after_conversion,
            {
                "save": "save_outputs",
                "error": "handle_error",
            },
        )

        workflow.add_edge("save_outputs", END)
        workflow.add_edge("handle_error", END)

        return workflow.compile()

    def _analyze_pdf(self, state: ProcessingState) -> ProcessingState:
        """Analyze PDF and extract metadata.

        Args:
            state: Current workflow state

        Returns:
            Updated state
        """
        console.print("\n[bold cyan]Step 1: Analyzing PDF[/bold cyan]")

        try:
            pdf_path = Path(state["pdf_path"])
            metadata = get_pdf_metadata(pdf_path)

            state["metadata"] = metadata
            state["page_count"] = metadata.get("pages", 0)
            state["status"] = "analyzed"

            console.print(f"✓ PDF analyzed: {metadata['pages']} pages", style="green")

        except Exception as e:
            error_msg = f"Analysis failed: {str(e)}"
            state["errors"].append(error_msg)
            state["status"] = "error"
            console.print(f"✗ {error_msg}", style="red")

        return state

    def _prepare_processing(self, state: ProcessingState) -> ProcessingState:
        """Prepare PDF for processing (optional page extraction).

        Args:
            state: Current workflow state

        Returns:
            Updated state
        """
        console.print("\n[bold cyan]Step 2: Preparing for Processing[/bold cyan]")

        try:
            # For now, we'll process the PDF directly
            # Page extraction can be enabled if needed for VLM processing
            state["pages_extracted"] = True
            state["status"] = "prepared"

            console.print("✓ PDF prepared for conversion", style="green")

        except Exception as e:
            error_msg = f"Preparation failed: {str(e)}"
            state["errors"].append(error_msg)
            state["status"] = "error"
            console.print(f"✗ {error_msg}", style="red")

        return state

    def _convert_document(self, state: ProcessingState) -> ProcessingState:
        """Convert PDF to structured document format.

        Args:
            state: Current workflow state

        Returns:
            Updated state
        """
        console.print("\n[bold cyan]Step 3: Converting Document[/bold cyan]")

        try:
            pdf_path = Path(state["pdf_path"])
            result = self.converter.convert_pdf(pdf_path)

            if result["success"]:
                state["conversion_result"] = result
                state["conversion_complete"] = True
                state["status"] = "converted"
                
                # Display conversion results with confidence scores
                console.print(
                    f"✓ Document converted successfully ({result['pages']} pages)", style="green"
                )
                
                # Display OCR confidence information
                if "ocr_confidence" in result:
                    confidence_pct = result["ocr_confidence"] * 100
                    confidence_style = "green" if result.get("layout_faithful", False) else "yellow"
                    console.print(
                        f"  OCR Confidence: {confidence_pct:.1f}% "
                        f"({'Layout Faithful' if result.get('layout_faithful', False) else 'Standard Quality'})",
                        style=confidence_style
                    )
                    
                    # Show per-page confidence if available
                    if "confidence_scores" in result and len(result["confidence_scores"]) > 1:
                        console.print("  Per-page confidence:", style="dim")
                        for page, score in result["confidence_scores"].items():
                            console.print(f"    {page}: {score*100:.1f}%", style="dim")
            else:
                error_msg = f"Conversion failed: {result.get('error', 'Unknown error')}"
                state["errors"].append(error_msg)
                state["status"] = "error"
                console.print(f"✗ {error_msg}", style="red")

        except Exception as e:
            error_msg = f"Conversion error: {str(e)}"
            state["errors"].append(error_msg)
            state["status"] = "error"
            console.print(f"✗ {error_msg}", style="red")

        return state

    def _save_outputs(self, state: ProcessingState) -> ProcessingState:
        """Save converted document to output files.

        Args:
            state: Current workflow state

        Returns:
            Updated state
        """
        console.print("\n[bold cyan]Step 4: Saving Outputs[/bold cyan]")

        try:
            pdf_path = Path(state["pdf_path"])
            output_dir = Path(state["output_dir"])
            document = state["conversion_result"]["document"]

            saved_files = self.converter.save_outputs(
                document, output_dir, pdf_path.stem
            )

            state["saved_files"] = {k: str(v) for k, v in saved_files.items()}
            state["output_saved"] = True
            state["status"] = "completed"

            console.print(
                f"✓ Output saved: {len(saved_files)} file(s)", style="bold green"
            )

        except Exception as e:
            error_msg = f"Save failed: {str(e)}"
            state["errors"].append(error_msg)
            state["status"] = "error"
            console.print(f"✗ {error_msg}", style="red")

        return state

    def _handle_error(self, state: ProcessingState) -> ProcessingState:
        """Handle errors in the workflow.

        Args:
            state: Current workflow state

        Returns:
            Updated state
        """
        console.print("\n[bold red]Error Handler[/bold red]")
        for error in state["errors"]:
            console.print(f"✗ {error}", style="red")

        state["status"] = "failed"
        return state

    def _should_continue_after_analysis(
        self, state: ProcessingState
    ) -> Literal["prepare", "error"]:
        """Determine next step after analysis.

        Args:
            state: Current workflow state

        Returns:
            Next node name
        """
        if state["status"] == "error":
            return "error"
        return "prepare"

    def _should_continue_after_preparation(
        self, state: ProcessingState
    ) -> Literal["convert", "error"]:
        """Determine next step after preparation.

        Args:
            state: Current workflow state

        Returns:
            Next node name
        """
        if state["status"] == "error":
            return "error"
        return "convert"

    def _should_continue_after_conversion(
        self, state: ProcessingState
    ) -> Literal["save", "error"]:
        """Determine next step after conversion.

        Args:
            state: Current workflow state

        Returns:
            Next node name
        """
        if state["status"] == "error" or not state.get("conversion_complete"):
            return "error"
        return "save"

    def process_pdf(self, pdf_path: Path, output_dir: Path) -> ProcessingState:
        """Process a PDF file through the workflow.

        Args:
            pdf_path: Path to the PDF file
            output_dir: Directory for output files

        Returns:
            Final workflow state
        """
        console.print(f"\n[bold blue]Processing PDF: {pdf_path.name}[/bold blue]")

        initial_state: ProcessingState = {
            "pdf_path": str(pdf_path),
            "output_dir": str(output_dir),
            "metadata": {},
            "page_count": 0,
            "pages_extracted": False,
            "conversion_complete": False,
            "output_saved": False,
            "extracted_pages": [],
            "conversion_result": {},
            "saved_files": {},
            "messages": [],
            "errors": [],
            "status": "pending",
        }

        final_state = self.graph.invoke(initial_state)

        console.print(f"\n[bold]Final Status: {final_state['status'].upper()}[/bold]")

        return final_state

