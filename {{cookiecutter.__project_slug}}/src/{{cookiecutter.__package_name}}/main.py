{%- if cookiecutter.action_kind == "python" -%}
"""{{ cookiecutter.project_name }}.

Roboto runs this one file as a script, in its Python environment: Python 3.13 with the Roboto SDK, numpy, pandas,
pyarrow, matplotlib, fsspec and orjson. Nothing else can be installed there, and only this file is shipped, so it must
not import other modules of this package.
"""

import logging

import roboto

logging.basicConfig(format="[%(levelname)4s:%(filename)s %(lineno)4s] %(message)s")
logger = logging.getLogger(name="{{ cookiecutter.__package_name }}")


def main(context: roboto.InvocationContext) -> None:
    logger.setLevel(context.log_level)

    ### EXAMPLE: Read a parameter ###
    # Values are strings. A parameter that names a secret returns the secret's value.
    # threshold = int(context.get_optional_parameter("threshold", "50"))

    action_input = context.get_input()
{% if cookiecutter.input_data_type == "files" %}
    if action_input.files:
        logger.info("Processing %d input file(s):", len(action_input.files))
        for file, _local_path in action_input.files:
            indent = "  "
            logger.info(
                "%sFile: %s (ID: %s)",
                indent,
                file.relative_path,
                file.file_id,
            )

            ### EXAMPLE: Work with file data ###
            # Input files are not downloaded before this script runs. Download one when you need its bytes, into the
            # working directory, which is also where outputs are collected; remove it when done:
            # local_path = context.input_dir / file.relative_path
            # file.download(local_path)

            ### EXAMPLE: Work with topic data ###
            # If this file has been ingested by Roboto,
            # the `file` resource provides a utility for listing the topics indexed within that file
            for topic in file.get_topics():
                logger.info(
                    "%sContains topic: %s (%s)",
                    indent,
                    topic.topic_name,
                    topic.schema_name,
                )

            # The `file` resource also provides utilities for efficiently fetching topic data
            # topic = file.get_topic("<topic_name>")  # e.g., "sensor_mag", "/rosout", etc
            # df = topic.get_data_as_df()
            # logger.info("%s%s has %d messages", indent, topic.topic_name, len(df))

    else:
        logger.info("No input files provided")
{%- else %}
    if action_input.topics:
        logger.info("Processing %d input topic(s):", len(action_input.topics))
        for topic in action_input.topics:
            indent = "  "
            logger.info(
                "%sTopic: %s (ID: %s, extracted from: %s)",
                indent,
                topic.topic_name,
                topic.topic_id,
                topic.association.association_id,
            )

            # Example: Fetch and process topic data efficiently
            # Topic data is fetched on-demand as a pandas DataFrame
            df = topic.get_data_as_df()
            logger.info("%sTopic has %d messages", indent, len(df))
    else:
        logger.info("No input topics provided")
{%- endif %}


if __name__ == "__main__":
    main(roboto.InvocationContext.from_env())
{%- else -%}
import roboto

from .logger import logger


def main(context: roboto.InvocationContext) -> None:
    logger.setLevel(context.log_level)

    action_input = context.get_input()
{% if cookiecutter.input_data_type == "files" %}
    if action_input.files:
        logger.info("Processing %d input file(s):", len(action_input.files))
        for file, _local_path in action_input.files:
            indent = "  "
            logger.info(
                "%sFile: %s (ID: %s, %d bytes)",
                indent,
                file.relative_path,
                file.file_id,
                file.record.size,
            )

            ### EXAMPLE: Work with file data ###
            # Input files are not downloaded before this action runs ("staged_inputs": false in action.json).
            # Download one when you need its bytes:
            # local_path = context.input_dir / file.relative_path
            # file.download(local_path)
            # Or set "staged_inputs": true in action.json to have Roboto download every input file first;
            # each `_local_path` is then where the file was downloaded.

            ### EXAMPLE: Work with topic data ###
            # If this file has been ingested by Roboto,
            # the `file` resource provides a utility for listing the topics indexed within that file
            for topic in file.get_topics():
                logger.info(
                    "%sContains topic: %s (%s)",
                    indent,
                    topic.topic_name,
                    topic.schema_name,
                )

            # The `file` resource also provides utilities for efficiently fetching topic data
            # topic = file.get_topic("<topic_name>")  # e.g., "sensor_mag", "/rosout", etc
            # df = topic.get_data_as_df()
            # logger.info("%s%s has %d messages", indent, topic.topic_name, len(df))

    else:
        logger.info("No input files provided")
{%- else %}
    if action_input.topics:
        logger.info("Processing %d input topic(s):", len(action_input.topics))
        for topic in action_input.topics:
            indent = "  "
            logger.info(
                "%sTopic: %s (ID: %s, extracted from: %s)",
                indent,
                topic.topic_name,
                topic.topic_id,
                topic.association.association_id,
            )

            # Example: Fetch and process topic data efficiently
            # Topic data is fetched on-demand as a pandas DataFrame
            df = topic.get_data_as_df()
            logger.info("%sTopic has %d messages", indent, len(df))
    else:
        logger.info("No input topics provided")
{%- endif %}
{%- endif %}
