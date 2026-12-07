import argparse

from src.hub import MODEL_DIR, HubModel


def main():
    parser = argparse.ArgumentParser()
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("-d", "--download", action="store_true")
    action.add_argument("-u", "--upload", action="store_true")
    parser.add_argument("-f", "--force", action="store_true")
    parser.add_argument("-o", "--out", default=MODEL_DIR)
    parser.add_argument("-i", "--input", default=MODEL_DIR)
    args = parser.parse_args()

    if args.download:
        hub = HubModel(args.out)
        hub.download(args.force)
    else:
        hub = HubModel(args.input)
        hub.upload(args.force)


if __name__ == "__main__":
    main()
