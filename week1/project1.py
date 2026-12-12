import json
import click


def load_records(path="student.json"):
    try:
        with open(path, "r", encoding="utf-8") as file:
            return [json.loads(line) for line in file if line.strip()]
    except FileNotFoundError:
        return []


def save_records(records, path="student.json"):
    with open(path, "w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record) + "\n")


@click.group()
def cli():
    """Student score CLI."""


@cli.command()
@click.argument("name")
@click.argument("score")
def add(name, score):
    if not name.isalpha():
        click.echo("Name should contain only letters (A-Z, a-z).")
        return

    try:
        numeric_score = int(score)
    except ValueError:
        click.echo("Score should be numeric and between 0-100.")
        return

    if not (0 <= numeric_score <= 100):
        click.echo("Score should be numeric and between 0-100.")
        return

    records = load_records()
    updated = False

    for record in records:
        if record.get("name", "").lower() == name.lower():
            record["name"] = name
            record["score"] = numeric_score
            updated = True
            break

    if not updated:
        records.append({"name": name, "score": numeric_score})

    save_records(records)

    if updated:
        click.echo(f"Updated {name}'s score to {numeric_score}.")
    else:
        click.echo(f"Added {name} with score {numeric_score}.")


@cli.command()
@click.argument("name")
def get(name):
    if not name.isalpha():
        click.echo("Name should contain only letters (A-Z, a-z).")
        return

    data = load_records()
    score = next(
        (d.get("score") for d in data if d.get("name", "").lower() == name.lower()),
        None,
    )

    if score is None:
        click.echo(f"No record found for {name}.")
    else:
        click.echo(f"Score of {name} is {score}")


@cli.command()
def average():
    data = load_records()
    scores = [d["score"] for d in data if isinstance(d.get("score"), (int, float))]

    if not scores:
        click.echo("No scores available to calculate an average.")
        return

    avg = sum(scores) / len(scores)
    click.echo(f"Average score: {avg:.2f}")


@cli.command()
@click.argument("n", default=5, type=int)
def top(n):
    if n <= 0:
        click.echo("Please provide a positive number for n.")
        return

    data = [
        d for d in load_records()
        if isinstance(d.get("score"), (int, float)) and "name" in d
    ]

    if not data:
        click.echo("No student records available.")
        return

    top_records = sorted(data, key=lambda x: x["score"], reverse=True)[:n]

    for rank, record in enumerate(top_records, start=1):
        click.echo(f"{rank}. {record['name']}: {record['score']}")


@cli.command()
def list():
    data = [
        d for d in load_records()
        if isinstance(d.get("score"), (int, float)) and "name" in d
    ]

    if not data:
        click.echo("No student records available.")
        return
    for rank, record in enumerate(data, start=1):
        click.echo(f"{rank}. {record['name']}: {record['score']}")

if __name__ == "__main__":
    cli()