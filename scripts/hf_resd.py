from src.hub import MODEL_DIR, HubModel
from src.hub_cli import HubCli

if __name__ == "__main__":
    cli = HubCli(HubModel, MODEL_DIR, "RESD_REPO_ID")
    cli.run()
