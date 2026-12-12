import json
from pathlib import Path
import click

DEFAULT_DATA_FILE = Path(__file__).resolve().parent / "student.json"


def load_records(path=DEFAULT_DATA_FILE):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return [json.loads(line) for line in file if line.strip()]
    except FileNotFoundError:
        return []


def save_records(records, path=DEFAULT_DATA_FILE):
    with open(path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")


def get_valid_records(path=DEFAULT_DATA_FILE):
    return [
        d for d in load_records(path)
        if isinstance(d.get("score"), (int, float))
        and not isinstance(d.get("score"), bool)
        and "name" in d
    ]


@click.group()
def cli():
    """Manage student scores from the command line."""


@cli.command()
@click.argument("name")
@click.argument("score")
@click.option("--data-file", type=click.Path(), default=str(DEFAULT_DATA_FILE), hidden=True)
def add(name, score, data_file):
    """Add a new student score or update an existing student's score."""
    if not name.isalpha():
        raise click.ClickException("Name should contain only letters (A-Z, a-z).")

    try:
        numeric_score = int(score)
    except ValueError:
        raise click.ClickException("Score should be numeric and between 0-100.")

    if not (0 <= numeric_score <= 100):
        raise click.ClickException("Score should be numeric and between 0-100.")

    records = load_records(data_file)
    updated = False

    for record in records:
        if record.get("name", "").lower() == name.lower():
            record["name"] = name
            record["score"] = numeric_score
            updated = True
            break

    if not updated:
        records.append({"name": name, "score": numeric_score})

    save_records(records, data_file)

    if updated:
        click.echo(f"Updated {name}'s score to {numeric_score}.")
    else:
        click.echo(f"Added {name} with score {numeric_score}.")


@cli.command()
@click.argument("name")
@click.option("--data-file", type=click.Path(), default=str(DEFAULT_DATA_FILE), hidden=True)
def get(name, data_file):
    """Fetch a student's score by name."""
    if not name.isalpha():
        raise click.ClickException("Name should contain only letters (A-Z, a-z).")

    data = load_records(data_file)
    score = next(
        (d.get("score") for d in data if d.get("name", "").lower() == name.lower()),
        None,
    )

    if score is None:
        raise click.ClickException(f"No record found for {name}.")

    click.echo(f"Score of {name} is {score}")


@cli.command()
@click.option("--data-file", type=click.Path(), default=str(DEFAULT_DATA_FILE), hidden=True)
def average(data_file):
    """Calculate and display the average score across all valid records."""
    records = get_valid_records(data_file)
    if not records:
        raise click.ClickException("No scores available to calculate an average.")

    avg = sum(d["score"] for d in records) / len(records)
    click.echo(f"Average score: {avg:.2f}")


@cli.command()
@click.argument("n", default=5, type=int)
@click.option("--data-file", type=click.Path(), default=str(DEFAULT_DATA_FILE), hidden=True)
def top(n, data_file):
    """Show the top N students sorted by score descending."""
    if n <= 0:
        raise click.ClickException("Please provide a positive number for n.")

    data = get_valid_records(data_file)
    if not data:
        raise click.ClickException("No student records available.")

    top_records = sorted(data, key=lambda x: x["score"], reverse=True)[:n]
    for rank, record in enumerate(top_records, start=1):
        click.echo(f"{rank}. {record['name']}: {record['score']}")


@cli.command(name="list")
@click.option("--data-file", type=click.Path(), default=str(DEFAULT_DATA_FILE), hidden=True)
def list_students(data_file):
    """List all student records in order."""
    data = get_valid_records(data_file)
    if not data:
        raise click.ClickException("No student records available.")

    for rank, record in enumerate(data, start=1):
        click.echo(f"{rank}. {record['name']}: {record['score']}")


if __name__ == "__main__":
    cli()