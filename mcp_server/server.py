from pathlib import Path
import sys

from mcp.server.fastmcp import FastMCP


# Allow this server to be launched directly with `python mcp_server/server.py`
# by ensuring the repository root is importable.
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.tools.care_tool import has_positive_keyword, has_red_flag_signal


mcp = FastMCP("medical-care-server")


@mcp.tool()
def recommend_intermediate_care(clinical_text: str) -> str:
    """Genere une recommandation intermediaire prudente a partir des donnees cliniques patient."""
    if has_red_flag_signal(clinical_text):
        return (
            "Recommandation intermediaire MCP : avis medical rapide recommande, surveillance rapprochee, "
            "limitation des efforts et consultation urgente si aggravation."
        )

    if has_positive_keyword(clinical_text, "fievre") or has_positive_keyword(clinical_text, "toux"):
        return (
            "Recommandation intermediaire MCP : repos, hydratation, surveillance de la temperature "
            "et consultation si la gene respiratoire ou la fatigue augmentent."
        )

    return (
        "Recommandation intermediaire MCP : surveillance clinique simple, repos et consultation "
        "si apparition de nouveaux symptomes."
    )


if __name__ == "__main__":
    mcp.run()
