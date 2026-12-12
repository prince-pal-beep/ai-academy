from click.testing import CliRunner
from project1 import cli, load_records, save_records


def test_add_and_get_student(tmp_path):
    data_file = tmp_path / "student.json"
    runner = CliRunner()

    res_add = runner.invoke(cli, ["add", "Alice", "85", "--data-file", str(data_file)])
    assert res_add.exit_code == 0
    assert "Added Alice with score 85." in res_add.output

    res_get = runner.invoke(cli, ["get", "alice", "--data-file", str(data_file)])
    assert res_get.exit_code == 0
    assert "Score of alice is 85" in res_get.output


def test_add_updates_existing_student(tmp_path):
    data_file = tmp_path / "student.json"
    runner = CliRunner()

    runner.invoke(cli, ["add", "Alice", "70", "--data-file", str(data_file)])
    res_update = runner.invoke(cli, ["add", "alice", "95", "--data-file", str(data_file)])

    assert res_update.exit_code == 0
    assert "Updated alice's score to 95." in res_update.output

    records = load_records(data_file)
    assert len(records) == 1
    assert records[0] == {"name": "alice", "score": 95}


def test_validation_errors(tmp_path):
    data_file = tmp_path / "student.json"
    runner = CliRunner()

    for args, msg in [
        (["add", "Alice123", "80", "--data-file", str(data_file)], "Name should contain only letters"),
        (["add", "Alice", "abc", "--data-file", str(data_file)], "Score should be numeric and between 0-100."),
        (["add", "Alice", "101", "--data-file", str(data_file)], "Score should be numeric and between 0-100."),
        (["add", "Alice", "--data-file", str(data_file), "--", "-1"], "Score should be numeric and between 0-100."),
    ]:
        res = runner.invoke(cli, args)
        assert res.exit_code != 0
        assert msg in res.output

    assert load_records(data_file) == []


def test_average_top_and_list(tmp_path):
    data_file = tmp_path / "student.json"
    save_records(
        [
            {"name": "Bob", "score": 60},
            {"name": "Alice", "score": 90},
            {"name": "Charlie", "score": 75},
        ],
        path=data_file,
    )
    runner = CliRunner()

    res_avg = runner.invoke(cli, ["average", "--data-file", str(data_file)])
    assert res_avg.exit_code == 0
    assert "Average score: 75.00" in res_avg.output

    res_top = runner.invoke(cli, ["top", "2", "--data-file", str(data_file)])
    assert res_top.exit_code == 0
    assert res_top.output.strip().splitlines() == ["1. Alice: 90", "2. Charlie: 75"]

    res_list = runner.invoke(cli, ["list", "--data-file", str(data_file)])
    assert res_list.exit_code == 0
    assert res_list.output.strip().splitlines() == [
        "1. Bob: 60",
        "2. Alice: 90",
        "3. Charlie: 75",
    ]


def test_empty_or_missing_file(tmp_path):
    missing_file = tmp_path / "does_not_exist.json"
    runner = CliRunner()

    for args, msg in [
        (["get", "Alice", "--data-file", str(missing_file)], "No record found for Alice."),
        (["average", "--data-file", str(missing_file)], "No scores available to calculate an average."),
        (["list", "--data-file", str(missing_file)], "No student records available."),
    ]:
        res = runner.invoke(cli, args)
        assert res.exit_code != 0
        assert msg in res.output