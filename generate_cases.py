import os
import sys
import shutil
import time
from ansys.mapdl.core import launch_mapdl
from atexit import register
from PunchingML import Case
from PunchingML import FEMResult
from PunchingML import ResultSet
from PunchingML.utils import find_apdl
from PunchingML.utils import save_case


def main():
    wanted_cases_start = int(sys.argv[1])
    wanted_cases_end = int(sys.argv[2])

    wanted_cases = list(range(wanted_cases_start, wanted_cases_end + 1))

    existing_cases = []
    if os.path.exists("output"):
        existing_cases = os.listdir("output")

        wanted_cases = filter(lambda x: f"{x:05}.bin" not in existing_cases, wanted_cases)
        wanted_cases = filter(lambda x: f"{x:05}.div" not in existing_cases, wanted_cases)
        wanted_cases = list(wanted_cases)
    else:
        os.mkdir("output")

    for case_number in wanted_cases:
        if os.path.exists("run_dir"):
            shutil.rmtree("run_dir")
        os.mkdir("run_dir")

        apdl = launch_mapdl(
            exec_file=find_apdl(),
            # log_apdl=r"run_dir\apdl.log",
            run_location="run_dir",
            cleanup_on_exit=True,
            override=True,
            nproc=6,
            ram=1 * 750,
            set_no_abort=True,
            mapdl_output="run_dir/apdl_output.txt",
        )

        @register
        def cleanup():
            apdl.exit()

        case = Case.from_case_number(case_number)
        case.print_case()
        try:
            print(f"solving case: {case_number}", end=" ")
            case.analyze(apdl)
            print("solution successful")
        except:
            if not apdl.is_alive or apdl.post_processing.nsets == 1:
                print("solution failed")
                with open(f"output/{case_number:05}.div", "w") as o:
                    o.write("failed")
                continue

        save_case(apdl, case, f"output/{case_number:05}.bin")
        apdl.exit()
        time.sleep(10)


if __name__ == "__main__":
    main()
