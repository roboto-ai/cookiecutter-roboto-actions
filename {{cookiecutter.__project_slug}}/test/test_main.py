import inspect
import types
import typing

import roboto

from {{cookiecutter.__package_name}}.main import main


def test_main_function_signature_matches_expectation():
    """
    Validates that the main function conforms to the interface requirements
    documented in DEVELOPING.md:
    - Function signature: def main(context: roboto.InvocationContext) -> None
    - Single parameter of type roboto.InvocationContext
    - Return type of None
    """
    # Arrange / Act
    signature = inspect.signature(main)
    type_hints = typing.get_type_hints(main)
    parameters = list(signature.parameters.values())

    # Assert
    assert len(parameters) == 1, (
        f"main() must accept exactly {1} parameter, but found {len(parameters)}"
    )

    param = parameters[0]
    assert param.kind in {
        inspect.Parameter.POSITIONAL_OR_KEYWORD,
        inspect.Parameter.POSITIONAL_ONLY,
    }, (
        f"main() parameter 'context' must be positional or positional-or-keyword, "
        f"but found {param.kind}"
    )

    if param.name in type_hints:
        assert type_hints[param.name] == roboto.InvocationContext, (
            f"single main() parameter expected to be type of {roboto.InvocationContext.__name__}"
        )

    if "return" in type_hints:
        assert type_hints["return"] is types.NoneType, "main() expected to return None"
{%- if cookiecutter.action_kind == "python" %}


def test_main_py_imports_nothing_from_its_own_package():
    """
    Roboto ships only main.py and runs it as a script, so an import of another
    module of this package would fail there even though it works locally.
    """
    # Arrange
    import ast
    import importlib.util
    import pathlib

    package = "{{cookiecutter.__package_name}}"
    spec = importlib.util.find_spec(f"{package}.main")
    assert spec is not None and spec.origin is not None
    tree = ast.parse(pathlib.Path(spec.origin).read_text())

    def imports_own_package(node: ast.AST) -> bool:
        if isinstance(node, ast.ImportFrom):
            return node.level > 0 or (node.module or "").split(".")[0] == package
        if isinstance(node, ast.Import):
            return any(alias.name.split(".")[0] == package for alias in node.names)
        return False

    # Act
    own_imports = [node.lineno for node in ast.walk(tree) if imports_own_package(node)]

    # Assert
    assert own_imports == [], f"main.py imports its own package on lines {own_imports}"
{%- endif %}
{%- if cookiecutter.input_data_type == "files" %}


def test_main_reads_input_files_that_were_not_downloaded():
    """
    action.json states "staged_inputs": false, so Roboto downloads no input file
    before main() runs: each input file arrives with a local path of None, and
    main() must work from the file's metadata without downloading it.
    """
    # Arrange
    from unittest import mock

    file = mock.create_autospec(roboto.File, instance=True)
    file.relative_path = "logs/run.mcap"
    file.file_id = "fl_123"
    file.record.size = 1024
    file.get_topics.return_value = []
    context = mock.create_autospec(roboto.InvocationContext, instance=True)
    context.log_level = "INFO"
    context.get_input.return_value.files = [(file, None)]

    # Act
    main(context)

    # Assert
    file.download.assert_not_called()
{%- endif %}
