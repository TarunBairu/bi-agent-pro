from abc import ABC, abstractmethod
from typing import Dict, Any, Type, Optional
from pydantic import BaseModel
import logging
import time

logger = logging.getLogger("bi_agent_pro")

class BaseAgent(ABC):
    """
    Abstract Base Class for all BI-AGENT PRO Specialized Agents.
    Enforces standardized contract:
    - Agent metadata (name, description, objective)
    - Tool definitions
    - Input & Output Pydantic schemas
    - Structured execution lifecycle (validate -> execute -> format output -> log)
    - Error handling & validation
    """
    agent_name: str
    agent_description: str
    agent_objective: str
    available_tools: list
    input_schema: Type[BaseModel]
    output_schema: Type[BaseModel]

    def __init__(self):
        self.logger = logging.getLogger(f"bi_agent_pro.{self.agent_name}")

    def validate_input(self, input_data: Any) -> BaseModel:
        if isinstance(input_data, dict):
            return self.input_schema(**input_data)
        elif isinstance(input_data, self.input_schema):
            return input_data
        else:
            raise ValueError(f"[{self.agent_name}] Invalid input type: expected {self.input_schema.__name__}, got {type(input_data).__name__}")

    def run(self, input_data: Any) -> Dict[str, Any]:
        """
        Executes the agent lifecycle with timing, input validation, execution, and error handling.
        """
        start_time = time.time()
        self.logger.info(f"[{self.agent_name}] Starting execution...")
        try:
            validated_input = self.validate_input(input_data)
            output = self.execute(validated_input)
            duration = round(time.time() - start_time, 3)
            self.logger.info(f"[{self.agent_name}] Completed successfully in {duration}s")
            
            # Ensure output is compliant with output schema
            if isinstance(output, self.output_schema):
                output_dict = output.model_dump()
            elif isinstance(output, dict):
                output_dict = self.output_schema(**output).model_dump()
            else:
                raise ValueError(f"[{self.agent_name}] Invalid output type returned: {type(output)}")

            output_dict["execution_duration_seconds"] = duration
            return output_dict
        except Exception as e:
            duration = round(time.time() - start_time, 3)
            self.logger.error(f"[{self.agent_name}] Error during execution: {str(e)}", exc_info=True)
            return {
                "status": "failed",
                "error": str(e),
                "agent_name": self.agent_name,
                "execution_duration_seconds": duration
            }

    @abstractmethod
    def execute(self, input_data: BaseModel) -> Any:
        """
        Agent-specific business execution logic.
        """
        pass
