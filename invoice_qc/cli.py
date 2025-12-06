# invoice_qc/cli.py
import typer
import json
from pathlib import Path
from .extractor import extract_invoices_from_dir
from .validator import run_validation
from .models import ValidationSummary

app = typer.Typer()

def print_summary(summary: ValidationSummary):
    """Prints the human-readable summary to stdout."""
    typer.echo("\n--- Validation Summary ---")
    typer.echo(f"Total Invoices: {summary.total_invoices}")
    typer.echo(f"✅ Valid Invoices: {summary.valid_invoices}")
    typer.echo(f"❌ Invalid Invoices: {summary.invalid_invoices}")
    if summary.error_counts:
        typer.echo("\nTop Errors:")
        sorted_errors = sorted(summary.error_counts.items(), key=lambda item: item[1], reverse=True)
        for error, count in sorted_errors:
            typer.echo(f"- {error}: {count}")
    typer.echo("--------------------------")
    
    if summary.invalid_invoices > 0:
        raise typer.Exit(code=1)

@app.command()
def extract(
    pdf_dir: Path = typer.Option(..., "--pdf-dir", help="Directory containing PDF invoices."),
    output: Path = typer.Option("extracted_invoices.json", "--output", help="Path to save extracted JSON.")
):
    """Reads PDFs and saves structured data to a JSON file."""
    typer.echo(f"🚀 Starting extraction from {pdf_dir}...")
    extracted_data = extract_invoices_from_dir(pdf_dir)
    
    with open(output, 'w') as f:
        json.dump(extracted_data, f, indent=2, default=str)
        
    typer.echo(f"✅ Extracted {len(extracted_data)} invoices to {output}")


@app.command()
def validate(
    input: Path = typer.Option(..., "--input", help="Path to the extracted invoice JSON file."),
    report: Path = typer.Option("validation_report.json", "--report", help="Path to save the validation report.")
):
    """Loads invoice JSON and runs validation."""
    typer.echo(f"🔬 Starting validation on {input}...")
    
    with open(input, 'r') as f:
        invoice_data = json.load(f)
        
    results, summary = run_validation(invoice_data)
    
    report_data = {
        "summary": summary.model_dump(),
        "results": results
    }
    
    with open(report, 'w') as f:
        json.dump(report_data, f, indent=2, default=str)
        
    typer.echo(f"✅ Validation complete. Report saved to {report}")
    print_summary(summary)


@app.command(name="full-run")
def full_run_cli(
    pdf_dir: Path = typer.Option(..., "--pdf-dir", help="Directory containing PDF invoices."),
    report: Path = typer.Option("validation_report.json", "--report", help="Path to save the validation report.")
):
    """Runs extraction followed by validation (end-to-end)."""
    typer.echo("🏁 Starting Full Run: Extraction + Validation...")
    
    extracted_data = extract_invoices_from_dir(pdf_dir)
    results, summary = run_validation(extracted_data)
    
    report_data = {
        "summary": summary.model_dump(),
        "results": results
    }
    
    with open(report, 'w') as f:
        json.dump(report_data, f, indent=2, default=str)
    
    typer.echo(f"✅ Full Run Complete. Report saved to {report}")
    print_summary(summary)

if __name__ == "__main__":
    app()