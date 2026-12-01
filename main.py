import argparse
from pathlib import Path

from src.run_khan import run_khan
from src.run_sen import run_sen

def run_sen_main(input_folder, sen_iterations, reference, code_dir, sen_call, sen_profile):
    sen_output = Path("outputs") / f"{input_folder.name}_{args.sen_iterations}_{args.reference}_{args.sen_call}_{args.sen_profile}_sen.exr"
    
    run_sen(
        input_folder=input_folder,
        output_path=sen_output,
        iterations=args.sen_iterations,
        reference=args.reference,
        code_dir=args.code_dir,
        call=args.sen_call,
        profile=args.sen_profile,
    )
    
def run_khan_main(input_folder, sen_iterations, reference, code_dir, sen_call, sen_profile):
    khan_output = Path("outputs") / f"{input_folder.name}_{args.khan_iterations}_{args.sigma}_khan.exr"
    
    run_khan(
        input_folder=input_folder,
        output_path=khan_output,
        iterations=args.khan_iterations,
        sigma=args.sigma,
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CENG587 HDR Homework 2: Deghosting comparisons of Khan, Sen and ***."
    )

    Profiles = ["normal", "medium", "high"]
    sen_iterations = [1, 2, 3, 4, 5, 6, 8, 10]
    parser.add_argument("input_folder")
    parser.add_argument("--khan-all",type=bool, default=False)
    parser.add_argument("--sen-all",type=bool, default=False)
    parser.add_argument("--khan-iterations",type=int, default=4)
    parser.add_argument("--sigma", type=float, default=30)
    parser.add_argument("--sen-iterations",type=int,default=None)
    parser.add_argument("--reference",type=int,default=None)
    parser.add_argument("--code-dir",default="sen_code")
    parser.add_argument("--sen-call",default=None)
    parser.add_argument("--sen-profile", default="normal", choices=Profiles)

        
    args = parser.parse_args()
    input_folder = Path(args.input_folder)
    if not args.sen_all:
        run_sen_main(
            input_folder=input_folder,
            iterations=args.sen_iterations,
            reference=args.reference,
            code_dir=args.code_dir,
            call=args.sen_call,
            profile=args.sen_profile,
        )
    else:
        References = [ i for i in range(len(list(input_folder.glob("*.tiff"))))]
        for iteration in Sen_Iterations:
            for reference in References:
                for profile in Profiles:
                    run_sen_main(
                        input_folder=input_folder,
                        iterations=iteration,
                        reference=reference,
                        code_dir=args.code_dir,
                        call=args.sen_call,
                        profile=profile,
                    )
                    


    if not args.khan_all:
        run_khan_main(
            input_folder=input_folder,
            iterations=args.khan_iterations,
            sigma=args.sigma
        )
    else:
        Sigmas = [10, 15, 20, 30, 45, 60]
        Khan_Iterations =  [1, 2, 4, 6, 8, 10, 14]
        for sigma in Sigmas:
            for iteration in Khan_Iterations:
                run_khan_main(
                    input_folder=input_folder,
                    iterations=iteration,
                    sigma=.sigma
                )