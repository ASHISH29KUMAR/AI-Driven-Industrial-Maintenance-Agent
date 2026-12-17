
import os
import requests
import chromadb

from langchain_core.tools import tool
from langchain_huggingface import HuggingFaceEmbeddings
from .anomaly_detector import AnomalyDetector


# API configuration
API_URL = os.getenv(
    "API_URL", "http://127.0.0.1:8000"
).rstrip("/")

# ChromaDB configuration
CHROMA_HOST = os.getenv("CHROMA_HOST", "localhost")
CHROMA_PORT = int(os.getenv("CHROMA_PORT", "8001"))

COLLECTION_NAME = "technical_manuals"

# Load embedding model only once
_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = HuggingFaceEmbeddings(
            model_name="BAAI/bge-base-en-v1.5",
            model_kwargs={"device": "cpu"},
            encode_kwargs={"normalize_embeddings": True}
        )

    return _embedding_model


# TOOL 1: CHECK SPECIFIC MACHINE

@tool
def check_machine_status(machine_id: int):
    """Checks a specific machine's status and detects anomalies."""

    try:
        response = requests.get(
            f"{API_URL}/machines/{machine_id}",
            timeout=15
        )

        if response.status_code == 404:
            return f"Machine {machine_id} does not exist."

        if response.status_code == 500:
            return "Server error while checking machine status."

        if response.status_code != 200:
            return f"API Error: {response.status_code}"

        data = response.json()
        analysis = AnomalyDetector.analyze_machine(data)

        response_text = (
            f"Machine ID: {machine_id}\n"
            f"Model: {data.get('model_name')}\n"
            f"Status: {analysis['status']}\n"
            f"--- SENSOR READINGS ---\n"
            f"Temperature: {data.get('temperature')} K "
            f"(Normal: 300-315 K)\n"
            f"RPM: {data.get('rpm')} "
            f"(Normal: 1200-1800)\n"
            f"Torque: {data.get('torque')} Nm "
            f"(Normal: 40-60 Nm)\n"
            f"Tool Wear: {data.get('tool_wear')} min "
            f"(Limit: 200 min)\n"
        )

        if analysis["anomalies"]:
            response_text += (
                f"\n--- DETECTED ANOMALIES "
                f"({analysis['anomaly_count']}) ---\n"
            )

            for anomaly in analysis["anomalies"]:
                response_text += (
                    f"\n[{anomaly['severity']}] "
                    f"{anomaly['type']} ({anomaly['code']})\n"
                    f"Description: {anomaly['description']}\n"
                    f"Action: {anomaly['recommended_action']}\n"
                )
        else:
            response_text += (
                "\nNo anomalies detected. "
                "All sensors within normal parameters.\n"
            )

        return response_text

    except requests.RequestException as e:
        return f"Machine API connection error: {str(e)}"

    except Exception as e:
        return f"Machine Check Error: {str(e)}"


# TOOL 2: RAG-BASED TECHNICAL MANUAL LOOKUP

@tool
def lookup_manual(query: str) -> str:
    """Searches technical manuals for repair procedures,
    calibration guides and safety specifications using RAG."""

    try:
        if isinstance(query, dict):
            query = query.get("query", query.get("text", ""))

        query = str(query).strip()

        if not query:
            return "Please provide a valid technical question or error code."

        # Connect to ChromaDB
        client = chromadb.HttpClient(
            host=CHROMA_HOST,
            port=CHROMA_PORT
        )

        # Check whether the knowledge collection exists
        collection = client.get_collection(
            name=COLLECTION_NAME
        )

        # Generate query embedding
        model = get_embedding_model()
        query_vector = model.embed_query(query)

        # Retrieve relevant manual sections
        results = collection.query(
            query_embeddings=[query_vector],
            n_results=3
        )

        documents = results.get("documents")
        metadatas = results.get("metadatas", [])

        if not documents or not documents[0]:
            return "No relevant information found in the technical manual."

        response_text = "Technical Manual Excerpts:\n\n"

        for i, document in enumerate(documents[0][:3]):
            page_info = ""

            if metadatas and metadatas[0] and i < len(metadatas[0]):
                page = metadatas[0][i].get("page", "Unknown")
                page_info = f" [Page {page}]"

            response_text += (
                f"--- Excerpt {i + 1}{page_info} ---\n"
                f"{document}\n\n"
            )

        return response_text

    except Exception as e:
        return f"Manual Search Error: {str(e)}"


# TOOL 3: SCAN ALL MACHINES

@tool(return_direct=True)
def scan_for_failures(dummy: str = ""):
    """Scans all machines and identifies equipment anomalies."""

    try:
        response = requests.get(
            f"{API_URL}/machines/status",
            timeout=30
        )

        if response.status_code != 200:
            return f"Machine scan failed. API Status: {response.status_code}"

        data = response.json()

        if not isinstance(data, list):
            return "Error: Unexpected API response format."

        all_analyses = [
            AnomalyDetector.analyze_machine(machine)
            for machine in data
        ]

        machines_with_issues = [
            analysis
            for analysis in all_analyses
            if analysis["anomaly_count"] > 0
        ]

        if not machines_with_issues:
            return (
                "All machines are functioning normally. "
                "No anomalies detected."
            )

        report = (
            f"{len(machines_with_issues)} MACHINE(S) WITH ISSUES:\n\n"
        )

        for analysis in machines_with_issues[:10]:

            machine_data = next(
                (
                    machine for machine in data
                    if machine.get("machine_id") == analysis["machine_id"]
                ),
                None
            )

            report += (
                f"--- Machine {analysis['machine_id']} "
                f"({analysis['model_name']}) ---\n"
                f"Status: {analysis['status']}\n"
            )

            if machine_data:
                report += (
                    "SENSOR READINGS:\n"
                    f"Temperature: {machine_data.get('temperature', 'N/A')} K\n"
                    f"RPM: {machine_data.get('rpm', 'N/A')}\n"
                    f"Torque: {machine_data.get('torque', 'N/A')} Nm\n"
                    f"Tool Wear: {machine_data.get('tool_wear', 'N/A')} min\n"
                )

            report += (
                f"DETECTED ANOMALIES "
                f"({analysis['anomaly_count']}):\n"
            )

            for anomaly in analysis["anomalies"]:
                report += (
                    f"[{anomaly['severity']}] "
                    f"{anomaly['type']} ({anomaly['code']})\n"
                    f"Description: {anomaly['description']}\n"
                    f"Action: {anomaly['recommended_action']}\n"
                )

            report += "\n"

        if len(machines_with_issues) > 10:
            report += (
                f"... and {len(machines_with_issues) - 10} "
                "more machines with issues.\n"
            )

        return report

    except requests.RequestException as e:
        return f"Machine scan connection error: {str(e)}"

    except Exception as e:
        return f"Scan Error: {str(e)}"
