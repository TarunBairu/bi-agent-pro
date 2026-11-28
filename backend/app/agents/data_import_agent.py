import os
import shutil
from typing import Dict, Any, Optional
from app.agents.base_agent import BaseAgent
from app.schemas.dataset_schema import DataImportInput, DataImportOutput
from app.tools.import_tools import ImportTools
from app.config import settings

class DataImportAgent(BaseAgent):
    """
    Data Import Agent: Responsible for ingesting raw data files (CSV, XLSX, XLS),
    validating formats, inspecting sheets, extracting dimensions, profiling initial types,
    and preparing analysis-ready structured metadata.
    """
    agent_name: str = "Data Import Agent"
    agent_description: str = "Imports datasets into the application, detects schemas, validates formats, and prepares data for analytics."
    agent_objective: str = "Ingest CSV and Excel files, preserve original files, extract schemas, classify column types, and generate structured dataset metadata."
    available_tools: list = ["ImportTools.validate_file_extension", "ImportTools.load_dataframe", "ImportTools.classify_columns", "ImportTools.extract_preview"]
    input_schema = DataImportInput
    output_schema = DataImportOutput

    def execute(self, input_data: DataImportInput) -> DataImportOutput:
        filepath = input_data.filepath
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Dataset file not found at: {filepath}")

        # 1. Validate file extension
        ext = ImportTools.validate_file_extension(input_data.original_filename)

        # 2. Generate unique dataset ID if not provided
        dataset_id = input_data.dataset_id or ImportTools.generate_dataset_id()

        # 3. Preserve original file in uploads directory with secure naming
        secure_filename = f"{dataset_id}_{os.path.basename(input_data.original_filename)}"
        target_upload_path = os.path.join(settings.UPLOAD_DIR, secure_filename)

        # Copy file if it's not already in target upload path
        if os.path.abspath(filepath) != os.path.abspath(target_upload_path):
            shutil.copy2(filepath, target_upload_path)

        # 4. Load dataset using appropriate engine & sheet
        df, sheet_names, selected_sheet = ImportTools.load_dataframe(
            target_upload_path,
            sheet_name=input_data.sheet_name
        )

        # 5. Extract dimensions and schema
        rows, columns = df.shape
        column_names = [str(c) for c in df.columns.tolist()]

        # 6. Classify columns into numerical, categorical, and datetime
        data_types, classification = ImportTools.classify_columns(df)

        # 7. Extract preview records
        preview = ImportTools.extract_preview(df, n_rows=10)

        return DataImportOutput(
            dataset_id=dataset_id,
            filename=input_data.original_filename,
            file_format=ext.replace(".", "").upper(),
            rows=rows,
            columns=columns,
            column_names=column_names,
            data_types=data_types,
            column_types_summary=classification,
            sheets_available=sheet_names,
            selected_sheet=selected_sheet,
            preview=preview,
            original_path=target_upload_path,
            status="success",
            message=f"Successfully imported {rows} rows and {columns} columns from {input_data.original_filename}"
        )
