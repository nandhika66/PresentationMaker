
import os
import sys
import argparse
import traceback
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(
        description="PresentationMaker Pipeline Runner"
    )

    parser.add_argument("--workspace", required=True)
    parser.add_argument("--query", required=True)
    parser.add_argument("--slides", type=int, default=10)
    parser.add_argument("--audience", default="General audience")
    parser.add_argument(
        "--objective",
        default="Explain the requested topic clearly"
    )

    args = parser.parse_args()

    # Locate bundled Python modules.
    if getattr(sys, "frozen", False):
        base_dir = Path(sys._MEIPASS)
    else:
        base_dir = Path(__file__).resolve().parent

    workspace = Path(args.workspace).resolve()

    if not workspace.exists():
        raise FileNotFoundError(
            f"Workspace does not exist: {workspace}"
        )

    os.environ["PRESENTATIONMAKER_WORKSPACE"] = str(workspace)
    sys.path.insert(0, str(base_dir))

    try:
        from read_ppt import main as extract_ppt
        from build_embeddings import main as build_text_embeddings
        from build_image_records import main as build_image_records
        from build_image_embeddings import main as build_image_embeddings
        from config import OUTPUT_DIR

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        def run_stage(number, label, function):
            print(f"\nPIPELINE_STEP:{number}:{label}", flush=True)
            function()
            print(f"PIPELINE_PROGRESS:{number * 20}", flush=True)

        print("PresentationMaker pipeline started.", flush=True)

        run_stage(1, "Extracting PowerPoint content", extract_ppt)
        run_stage(2, "Building text embeddings", build_text_embeddings)
        run_stage(3, "Extracting image records", build_image_records)
        run_stage(4, "Building image embeddings", build_image_embeddings)

        print(
            "\nPIPELINE_STEP:5:Generating presentation",
            flush=True
        )

        # Import after extraction and embeddings are complete.
        from generate_presentation import main as generate_presentation

        output_path = generate_presentation(
            user_request=args.query,
            slide_count=args.slides,
            target_audience=args.audience,
            presentation_objective=args.objective
        )

        if not output_path:
            raise RuntimeError("No presentation was generated.")

        output_path = Path(output_path).resolve()

        if not output_path.is_file():
            raise FileNotFoundError(
                f"Generated PowerPoint not found: {output_path}"
            )

        print(f"OUTPUT_FILE={output_path}", flush=True)
        print("PIPELINE_PROGRESS:100", flush=True)
        print("PRESENTATIONMAKER_PIPELINE_COMPLETED", flush=True)

    except Exception:
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
