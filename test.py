from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file


def read_dir_content():
    working_dir = "calculator"
    root_contents = get_files_info(working_dir)
    print(root_contents)
    pkg_contents = get_files_info(working_dir, "pkg")
    print(pkg_contents)
    other_dir_contents = get_files_info(working_dir, "/Desktop")
    print(other_dir_contents)
    parent_dir_contents = get_files_info(working_dir, "../")
    print(parent_dir_contents)


def read_file_content():
    working_directory = "calculator"
    print(get_file_content(working_directory, "lorem.txt"))
    print(get_file_content(working_directory, "main.py"))
    print(get_file_content(working_directory, "pkg/calculator.py"))
    print(get_file_content(working_directory, "pkg/notexists.py"))
    print(get_file_content(working_directory, "/desktop"))

    # print(len(file_content))


def write_file_content():
    print(write_file("calculator", "lorem.txt", "wait, this isn't lorem ipsum"))
    print(write_file("calculator", "pkg/morelorem.txt", "lorem ipsum dolor sit amet"))
    # print(write_file("calculator", "pkg2/temp.txt", "this should be allowed"))
    print(write_file("calculator", "/tmp/temp.txt", "this should not be allowed"))


def run_python():
    working_dir = "calculator"
    print(run_python_file(working_dir, "main.py"))
    print(run_python_file(working_dir, "main.py", ["3 + 5"]))
    print(run_python_file(working_dir, "test.py"))


# read_dir_content()
# read_file_content()
# write_file_content()
run_python()
