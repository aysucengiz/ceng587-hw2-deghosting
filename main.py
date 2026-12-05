import argparse
from pathlib import Path

from src.run_khan import run_khan
from src.run_sen import run_sen

def run_sen_main(input_folder, sen_iterations, reference, code_dir, sen_call, sen_profile):
    sen_output = Path("outputs") / f"{input_folder.name}_{sen_iterations}_{reference}_{sen_call}_{sen_profile}_sen.exr"
    print(sen_output)
    print("------------------------")
    run_sen(
        input_folder=input_folder,
        output_path=sen_output,
        iterations=args.sen_iterations,
        reference=args.reference,
        code_dir=args.code_dir,
        call=args.sen_call,
        profile=args.sen_profile,
    )
    
def run_khan_main(input_folder, khan_iterations,sigma):
    khan_output = Path("outputs") / f"{input_folder.name}_{khan_iterations}_{sigma}_khan.exr"
    print(khan_output)
    print("------------------------")
    run_khan(
        input_folder=input_folder,
        output_path=khan_output,
        iterations=khan_iterations,
        sigma=sigma,
    )

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="CENG587 HDR Homework 2: Deghosting comparisons of Khan, Sen and ***."
    )

    Profiles = ["normal", "medium", "high"]
    sen_iterations = [1, 2, 3, 4, 5]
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
    parser.add_argument("--all-images",type=bool, default=False)

        
    args = parser.parse_args()
    input_folder = Path(args.input_folder)
    scenes = ["16","44","53","64","76","95","103","105","117","122","124","145","149","161","168","178","179","sogutozu_dl"]
    if args.all_images:
        for scene in scenes:
            inp = Path("inputs/" + scene)
            run_khan_main(
                input_folder=inp,
                khan_iterations=args.khan_iterations,
                sigma=args.sigma
            )
            run_sen_main(
                input_folder=inp,
                sen_iterations=args.sen_iterations,
                reference=args.reference,
                code_dir=args.code_dir,
                sen_call=args.sen_call,
                sen_profile=args.sen_profile,
            )
        
    else:
        if not args.khan_all:
            run_khan_main(
                input_folder=input_folder,
                khan_iterations=args.khan_iterations,
                sigma=args.sigma
            )
        else:
            Sigmas = [10, 15, 20, 30, 45, 60]
            Khan_Iterations =  [1, 2, 4, 6, 8, 10, 14]
            for sigma in Sigmas:
                for iteration in Khan_Iterations:
                    run_khan_main(
                        input_folder=input_folder,
                        khan_iterations=iteration,
                        sigma=sigma
                    )
        
        
        if not args.sen_all:
            run_sen_main(
                input_folder=input_folder,
                sen_iterations=args.sen_iterations,
                reference=args.reference,
                code_dir=args.code_dir,
                sen_call=args.sen_call,
                sen_profile=args.sen_profile,
            )
        else:
            References = [ i*2 for i in range(len(list(input_folder.glob("*.tiff")))//2)]
            for iteration in sen_iterations:
                for reference in References:
                    for profile in Profiles:
                        run_sen_main(
                            input_folder=input_folder,
                            sen_iterations=iteration,
                            reference=reference,
                            code_dir=args.code_dir,
                            sen_call=args.sen_call,
                            sen_profile=profile,
                        )
                        

