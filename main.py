import argparse
from dotenv import load_dotenv

load_dotenv()

from graph import build_graph


def main():
    parser = argparse.ArgumentParser(description="Generate a research whitepaper on any topic.")
    parser.add_argument("--topic", type=str, help="Research topic")
    args = parser.parse_args()

    topic = args.topic or input("Enter research topic: ").strip()
    if not topic:
        print("Error: topic cannot be empty.")
        return

    print(f"\nStarting research pipeline for: \"{topic}\"")
    print("=" * 60)

    app = build_graph()
    app.invoke({"topic": topic})

    print("=" * 60)
    print("Done.")


if __name__ == "__main__":
    main()
