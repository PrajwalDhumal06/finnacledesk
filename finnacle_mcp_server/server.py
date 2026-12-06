"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. Accepts no fields."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.

@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the authenticated employee (the person asking).
    
    This tool takes no input. It automatically returns the claims of whoever is asking,
    identified by the system (not by the AI model).
    
    Returns: A JSON list of expense claims for the authenticated employee, sorted by
    submission date (newest first). Each claim is an object with these fields:
    - claim_id: The unique claim identifier (e.g., "EXP-0033")
    - employee_id: The employee who made the claim
    - expense_date: Date the expense occurred, format YYYY-MM-DD
    - vendor: Name of the vendor or merchant
    - category: Expense category (e.g., "meal", "local_conveyance", "client_entertainment")
    - amount: Amount in rupees (numeric)
    - status: Claim status (e.g., "pending", "approved")
    - decided_by: Who approved/rejected the claim, or empty if pending
    - submitted_on: Date the claim was submitted, format YYYY-MM-DD
    
    If the employee has no claims, returns an empty list [].
    """
    # Step 4: Extract and validate asker_id
    asker_id = asker_id_from(ctx)
    if not asker_id:
        raise RuntimeError("No asker provided in request metadata")
    
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Step 5: Read and parse CSV file
    claims_file = Path("data/expense_claims.csv")
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Step 6: Filter claims for the asker
    my_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]
    
    # Step 7: Sort by submitted_on date, newest first
    my_claims_sorted = sorted(my_claims, key=lambda c: c["submitted_on"], reverse=True)
    
    # Step 8: Return as JSON string
    return json.dumps(my_claims_sorted, ensure_ascii=False)

