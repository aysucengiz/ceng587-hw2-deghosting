import argparse
from pathlib import Path

from src.run_khan import run_khan
from src.run_sen import run_sen


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CENG587 HDR Homework 2: Deghosting comparisons of Khan, Sen and ***."
    )

    parser.add_argument("input_folder", default="inputs/16")
    parser.add_argument("--khan-iterations",type=int, default=4)
    parser.add_argument("--sigma", type=float, default=30)
    parser.add_argument("--sen-iterations",type=int,default=None)
    parser.add_argument("--reference",type=int,default=None)
    parser.add_argument("--code-dir",default="sen_code")
    parser.add_argument("--sen-call",default=None)
    parser.add_argument("--sen-profile", default="normal", choices=["normal", "medium", "high"])

    args = parser.parse_args()
    input_folder = Path(args.input_folder)

    khan_output = Path("outputs") / f"{input_folder.name}_khan.exr"
    sen_output = Path("outputs") / f"{input_folder.name}_sen.exr"
    """
    run_sen(
        input_folder=input_folder,
        output_path=sen_output,
        iterations=args.sen_iterations,
        reference=args.reference,
        code_dir=args.code_dir,
        call=args.sen_call,
        profile=args.sen_profile,
    )
    """
    run_khan(
        input_folder=input_folder,
        output_path=khan_output,
        iterations=args.khan_iterations,
        sigma=args.sigma,
    )