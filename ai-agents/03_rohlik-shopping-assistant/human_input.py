"""
Approving the agent's actions in the terminal (human in the loop).

When the agent is about to put something in the cart, LangChain pauses it and
sends a description of what it wants to do over here. This module prints that
nicely, asks you, and hands your decision back.

There are three possible decisions:
  approve — do it exactly as the agent proposed
  edit    — change the arguments (e.g. the quantity) and then do it
  reject  — do not do it; the agent is told why
"""

import json


def _print_action(index: int, total: int, action: dict, allowed: list[str]) -> None:
    """Print exactly what the agent wants to do."""
    print()
    print("=" * 70)
    print(f"⏸️  APPROVAL {index}/{total}")
    print("=" * 70)
    print(f"Tool:       {action['name']}")
    print("Arguments:")
    print(json.dumps(action["args"], indent=2, ensure_ascii=False))
    if action.get("description"):
        print(f"\n{action['description']}")
    print(f"\nAllowed: {', '.join(allowed)}")


def _ask_one(action: dict, allowed: list[str]) -> dict:
    """Ask for a single decision and return it in the format LangChain expects."""
    # Build the menu only from what is allowed for this particular tool.
    menu = []
    if "approve" in allowed:
        menu.append("[a] Approve")
    if "edit" in allowed:
        menu.append("[e] Edit")
    if "reject" in allowed:
        menu.append("[r] Reject")
    print("  " + "   ".join(menu))

    while True:
        choice = input("Your choice: ").strip().lower()

        if choice == "a" and "approve" in allowed:
            print("✅ Approved")
            return {"type": "approve"}

        if choice == "r" and "reject" in allowed:
            reason = input("Why? (the agent will see this): ").strip()
            print("❌ Rejected")
            return {"type": "reject", "message": reason or "The user rejected the action."}

        if choice == "e" and "edit" in allowed:
            print("\nCurrent arguments:")
            print(json.dumps(action["args"], indent=2, ensure_ascii=False))
            print("Type the new arguments as JSON (Enter = leave unchanged):")
            raw = input("> ").strip()
            if not raw:
                new_args = action["args"]
            else:
                try:
                    new_args = json.loads(raw)
                except json.JSONDecodeError as e:
                    print(f"⚠️  That is not valid JSON ({e}). Try again.")
                    continue
            print("✏️  Edited")
            return {
                "type": "edit",
                "edited_action": {"name": action["name"], "args": new_args},
            }

        print("⚠️  Did not understand that, try again.")


def get_human_decisions(interrupt_data: dict) -> list[dict]:
    """Walk through every pending action and return the list of decisions.

    Args:
        interrupt_data: the contents of `result["__interrupt__"][0].value` as
            produced by LangChain. It has the keys `action_requests` (what the
            agent wants to do) and `review_configs` (what is allowed for that
            tool).

    Returns:
        A list of decisions in the same order as the actions. It is passed back
        to the agent via `Command(resume={"decisions": decisions})`.
    """
    actions = interrupt_data["action_requests"]
    # Turn the configs into a dict: tool_name -> allowed decisions.
    configs = {c["action_name"]: c for c in interrupt_data["review_configs"]}

    print("\n" + "🔔" * 35)
    print("THE AGENT IS WAITING FOR YOUR APPROVAL")
    print("🔔" * 35)

    decisions = []
    for i, action in enumerate(actions, start=1):
        allowed = configs.get(action["name"], {}).get(
            "allowed_decisions", ["approve", "reject"]
        )
        _print_action(i, len(actions), action, allowed)
        decisions.append(_ask_one(action, allowed))

    return decisions
