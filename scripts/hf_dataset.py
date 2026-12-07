from src.hub import DATA_DIR, HubData
from src.hub_cli import HubCli

if __name__ == "__main__":
    cli = HubCli(HubData, DATA_DIR, "DATASET_REPO_ID")
    cli.run()
