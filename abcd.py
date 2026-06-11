#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Code Gladiators — Full Event Edition (final merged)
- Full UI (menus, language selection, levels, sequential problems)
- Robust checker (visible + hidden tests)
- Safe templates for Python, C, C++, Java (no blocking sys.stdin issues)
- Hidden test generators
- Reward launcher (uses pygame if available; falls back to a message)
"""

import os
import sys
import shutil
import time
import math
import random
import subprocess
import re
import tempfile
from typing import List, Dict, Any
import pygame as _pg
import sys as _sys
import random as _random
# -------------------- Attempt Log --------------------
attempt_log = {
    "Easy": {},
    "Medium": {},
    "Hard": {}
}


# Optional: pygame for reward games
try:
    import pygame
except Exception:
    pygame = None

# ------------------- Config -------------------                   # seconds per test execution
HIDDEN_TESTS_PER_PROBLEM = 10
SUBMISSION_BASENAME = "submission"    # file name (extension added per language)
SHOW_DEBUG = False

# ------------------- Languages -------------------
LANGUAGES = {
    "1": {
        "ext": ".py",
        "name": "Python",
        "run": ["python"]
    },
    "2": {
        "ext": ".cpp",
        "name": "C++",
        "compile": ["g++"],
        "run": []
    },
    "3": {
        "ext": ".c",
        "name": "C",
        "compile": ["gcc"],
        "run": []
    },
    "4": {
        "ext": ".java",
        "name": "Java",
        "compile": ["javac"],
        "run": ["java"]
    }
}


# ------------------- PROBLEMS (safe templates) -------------------
PROBLEMS: Dict[str, List[Dict[str, Any]]] = {
    "Easy": [
        {
            "id": "E1",
            "title": "Print Numbers (Loop)",
            "description": "Write a program to print numbers from 1 to N on one line, separated by spaces.",
            "visible": [
                {"input": "5\n", "expected": "1 2 3 4 5"},
                {"input": "3\n", "expected": "1 2 3"},
            ],
            "hidden": {"type": "print_numbers", "min": 1, "max": 20},
            "templates": {
                ".py": "n = int(input())\n# TODO: print numbers from 1 to n\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\", &n); // TODO: print numbers 1..n\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin >> n; // TODO: print numbers 1..n\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); // TODO: print numbers 1..n\nSystem.out.println(\"answer\"); }}\n",
            }
        },
        {
            "id": "E2",
            "title": "Even or Odd (Condition)",
            "description": "Write a program that checks if a number is EVEN or ODD.",
            "visible": [
                {"input": "7\n", "expected": "ODD"},
                {"input": "4\n", "expected": "EVEN"},
            ],
            "hidden": {"type": "evenodd", "min": 1, "max": 1000},
            "templates": {
                ".py": "n = int(input())\n# TODO: check even or odd\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\", &n); // TODO: check even or odd\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin >> n; // TODO: check even or odd\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); // TODO: check even or odd\nSystem.out.println(\"answer\"); }}\n",
            }
        },
        {
            "id": "E3",
            "title": "Sum of Array (Array)",
            "description": "Write a program to find the sum of N integers.",
            "visible": [
                {"input": "5\n10 20 30 40 50\n", "expected": "150"},
                {"input": "3\n1 2 3\n", "expected": "6"},
            ],
            "hidden": {"type": "sum_array", "min": 1, "max": 50},
            "templates": {
                ".py": "n = int(input())\narr = list(map(int, input().split()))\n# TODO: find sum\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\", &n); int arr[n]; for(int i=0;i<n;i++) scanf(\"%d\",&arr[i]); // TODO: sum\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin >> n; vector<int> arr(n); for(int i=0;i<n;i++) cin>>arr[i]; // TODO: sum\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); int[] arr=new int[n]; for(int i=0;i<n;i++) arr[i]=sc.nextInt(); // TODO: sum\nSystem.out.println(\"answer\"); }}\n",
            }
        },
        {
            "id": "E4",
            "title": "Count Even Numbers (Loop + Condition + Array)",
            "description": "Write a program to count how many numbers in an array are even.",
            "visible": [
                {"input": "6\n1 2 3 4 5 6\n", "expected": "3"},
                {"input": "4\n11 13 15 17\n", "expected": "0"},
            ],
            "hidden": {"type": "count_even", "min": 1, "max": 100},
            "templates": {
                ".py": "n = int(input())\narr = list(map(int, input().split()))\n# TODO: count even numbers\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\", &n); int arr[n]; for(int i=0;i<n;i++) scanf(\"%d\",&arr[i]); // TODO: count evens\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin >> n; vector<int> arr(n); for(int i=0;i<n;i++) cin>>arr[i]; // TODO: count evens\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); int[] arr=new int[n]; for(int i=0;i<n;i++) arr[i]=sc.nextInt(); // TODO: count evens\nSystem.out.println(\"answer\"); }}\n",
            }
        },
    ],

    "Medium": [
        {
            "id": "M1",
            "title": "Remove Duplicates (List)",
            "description": "Write a program to remove duplicates from a list while keeping the order.",
            "visible": [
                {"input": "7\n1 2 2 3 4 1 5\n", "expected": "1 2 3 4 5"},
                {"input": "5\n10 10 20 30 20\n", "expected": "10 20 30"},
            ],
            "hidden": {"type": "remove_duplicates", "min": 1, "max": 50},
            "templates": {
                ".py": "n = int(input())\narr = list(map(int, input().split()))\n# TODO: remove duplicates while keeping order\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\", &n); int arr[n]; for(int i=0;i<n;i++) scanf(\"%d\",&arr[i]); // TODO: remove duplicates\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin >> n; vector<int> arr(n); for(int i=0;i<n;i++) cin>>arr[i]; // TODO: remove duplicates\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); int[] arr=new int[n]; for(int i=0;i<n;i++) arr[i]=sc.nextInt(); // TODO: remove duplicates\nSystem.out.println(\"answer\"); }}\n",
            }
        },
        {
            "id": "M2",
            "title": "Count Vowels (String)",
            "description": "Write a program to count the number of vowels (a, e, i, o, u) in a string.",
            "visible": [
                {"input": "hello world\n", "expected": "3"},
                {"input": "CODE Gladiator\n", "expected": "6"},
            ],
            "hidden": {"type": "count_vowels", "pool": ["test case", "programming", "event", "challenge"]},
            "templates": {
                ".py": "s = input().strip()\n# TODO: count vowels\nprint('answer')\n",
                ".c": "#include <stdio.h>\n#include <string.h>\nint main(){ char s[1000]; fgets(s,1000,stdin); // TODO: count vowels\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ string s; getline(cin,s); // TODO: count vowels\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); String s=sc.nextLine(); // TODO: count vowels\nSystem.out.println(\"answer\"); }}\n",
            }
        },
        {
            "id": "M3",
            "title": "Diagonal Sum (2D Array + Condition)",
            "description": "Write a program to calculate the sum of the main diagonal of a square matrix.",
            "visible": [
                {"input": "3\n1 2 3\n4 5 6\n7 8 9\n", "expected": "15"},
                {"input": "2\n10 20\n30 40\n", "expected": "50"},
            ],
            "hidden": {"type": "diagonal_sum", "min": 1, "max": 10},
            "templates": {
                ".py": "n = int(input())\nmatrix = [list(map(int,input().split())) for _ in range(n)]\n# TODO: sum diagonal\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\",&n); int a[n][n]; for(int i=0;i<n;i++) for(int j=0;j<n;j++) scanf(\"%d\",&a[i][j]); // TODO: sum diagonal\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin>>n; vector<vector<int>> a(n, vector<int>(n)); for(int i=0;i<n;i++) for(int j=0;j<n;j++) cin>>a[i][j]; // TODO: sum diagonal\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); int[][] a=new int[n][n]; for(int i=0;i<n;i++) for(int j=0;j<n;j++) a[i][j]=sc.nextInt(); // TODO: sum diagonal\nSystem.out.println(\"answer\"); }}\n",
            }
        },
    ],

    "Hard": [
        {
            "id": "H1",
            "title": "The Gladiator’s Challenge (All-in-One)",
            "description": "You are given a square matrix of size N × N. Flatten it into a list, count how many numbers are prime, and print YES if that count itself is a palindrome, else NO.",
            "visible": [
                    {"input": "3\n2 3 4\n5 6 7\n8 9 11\n", "expected": "YES"},  # primes=5 → "5" is palindrome
                    {"input": "2\n1 2\n3 4\n", "expected": "YES"},  # primes=2 → "2" is palindrome
                    {"input": "2\n4 6\n8 9\n", "expected": "YES"},   # primes=0 → "0" is palindrome
                ],
            "hidden": {"type": "gladiator_challenge", "min": 2, "max": 5},
            "templates": {
                ".py": "n = int(input())\nmatrix = [list(map(int,input().split())) for _ in range(n)]\n# TODO: flatten, count primes, check palindrome\nprint('answer')\n",
                ".c": "#include <stdio.h>\nint main(){ int n; scanf(\"%d\",&n); int a[n][n]; for(int i=0;i<n;i++) for(int j=0;j<n;j++) scanf(\"%d\",&a[i][j]); // TODO: flatten, count primes, check palindrome\nprintf(\"answer\\n\"); return 0; }\n",
                ".cpp": "#include <bits/stdc++.h>\nusing namespace std; int main(){ int n; cin>>n; vector<vector<int>> a(n, vector<int>(n)); for(int i=0;i<n;i++) for(int j=0;j<n;j++) cin>>a[i][j]; // TODO: flatten, count primes, check palindrome\ncout << \"answer\"; return 0; }\n",
                ".java": "import java.util.*; public class Submission{ public static void main(String[]args){ Scanner sc=new Scanner(System.in); int n=sc.nextInt(); int[][] a=new int[n][n]; for(int i=0;i<n;i++) for(int j=0;j<n;j++) a[i][j]=sc.nextInt(); // TODO: flatten, count primes, check palindrome\nSystem.out.println(\"answer\"); }}\n",
                

            }
        },
    ]
}
# ------------------- Hidden Test Generators (with edge cases) -------------------

import random

# ---------- Easy Level ----------

def gen_print_numbers(min=1, max=20):
    edge_cases = [1, max]
    if random.random() < 0.3:
        n = random.choice(edge_cases)
    else:
        n = random.randint(min, max)
    expected = " ".join(str(i) for i in range(1, n+1))
    return f"{n}\n", expected


def gen_evenodd(min=1, max=1000):
    edge_cases = [1, max]
    if random.random() < 0.3:
        n = random.choice(edge_cases)
    else:
        n = random.randint(min, max)
    expected = "EVEN" if n % 2 == 0 else "ODD"
    return f"{n}\n", expected


def gen_sum_array(min=1, max=50):
    edge_cases = [
        [0, 0, 0],   # all zeros
        [7],         # single element
    ]
    if random.random() < 0.3:
        arr = random.choice(edge_cases)
    else:
        n = random.randint(1, 10)
        arr = [random.randint(min, max) for _ in range(n)]
    expected = str(sum(arr))
    return f"{len(arr)}\n{' '.join(map(str, arr))}\n", expected


def gen_count_even(min=1, max=100):
    edge_cases = [
        [1, 3, 5, 7],   # all odd
        [2, 4, 6, 8],   # all even
    ]
    if random.random() < 0.3:
        arr = random.choice(edge_cases)
    else:
        n = random.randint(1, 10)
        arr = [random.randint(min, max) for _ in range(n)]
    expected = str(sum(1 for x in arr if x % 2 == 0))
    return f"{len(arr)}\n{' '.join(map(str, arr))}\n", expected


def gen_remove_duplicates(min=1, max=50):
    n = random.randint(5, 10)
    arr = [random.randint(min, max) for _ in range(n)]
    seen, unique = set(), []
    for x in arr:
        if x not in seen:
            seen.add(x)
            unique.append(x)
    expected = " ".join(map(str, unique))
    return f"{n}\n{' '.join(map(str, arr))}\n", expected


def gen_count_vowels(pool=None):
    if pool is None:
        pool = ["hello world", "programming", "event", "challenge"]
    edge_cases = [
        "",                     # empty string
        "Hello hELLo HELLO",    # same word, diff case
    ]
    if random.random() < 0.3:
        s = random.choice(edge_cases)
    else:
        s = random.choice(pool)
    vowels = sum(1 for c in s.lower() if c in "aeiou")
    return s + "\n", str(vowels)


def gen_diagonal_sum(min=1, max=10):
    n = random.randint(2, 4)
    matrix = [[random.randint(min, max) for _ in range(n)] for _ in range(n)]
    expected = str(sum(matrix[i][i] for i in range(n)))
    input_str = f"{n}\n" + "\n".join(" ".join(map(str, row)) for row in matrix) + "\n"
    return input_str, expected


# ---------- Medium Level ----------

def gen_factorial(min=0, max=12):
    edge_cases = [0, max]
    if random.random() < 0.3:
        n = random.choice(edge_cases)
    else:
        n = random.randint(min, max)
    # compute factorial
    f = 1
    for i in range(2, n+1):
        f *= i
    return f"{n}\n", str(f)


def gen_palindrome_number(min=0, max=10**6):
    edge_cases = [0, 5, 999999]  # single-digit, smallest, largest allowed
    if random.random() < 0.3:
        n = random.choice(edge_cases)
    else:
        n = random.randint(min, max)
    expected = "YES" if str(n) == str(n)[::-1] else "NO"
    return f"{n}\n", expected


def gen_unique_words(pool=None):
    if pool is None:
        pool = ["Hello hello world", "One two three one TWO", "Mix mix MIX word"]
    edge_cases = [
        "",                         # empty line
        "Hello hELLo HELLO",        # all same, diff case
    ]
    if random.random() < 0.3:
        s = random.choice(edge_cases)
    else:
        s = random.choice(pool)
    words = s.strip().split()
    unique = set(w.lower() for w in words)
    return s + "\n", str(len(unique))


# ---------- Hard Level ----------

def is_prime(x: int) -> bool:
    if x < 2:
        return False
    for i in range(2, int(x**0.5) + 1):
        if x % i == 0:
            return False
    return True


def is_palindrome_number(x: int) -> bool:
    s = str(x)
    return s == s[::-1]


def gen_gladiator_challenge(min=2, max=5):
    edge_cases = [
        [[4, 6], [8, 9]],   # no primes → count=0 → YES
    ]
    if random.random() < 0.3:
        matrix = random.choice(edge_cases)
        n = len(matrix)
    else:
        n = random.randint(min, max)
        matrix = [[random.randint(1, 30) for _ in range(n)] for _ in range(n)]
    flattened = [x for row in matrix for x in row]
    prime_count = sum(1 for x in flattened if is_prime(x))
    expected = "YES" if is_palindrome_number(prime_count) else "NO"
    input_str = f"{n}\n" + "\n".join(" ".join(map(str, row)) for row in matrix) + "\n"
    return input_str, expected


def gen_primes_to_n(min=1, max=200):
    edge_cases = [1, 2, max]
    if random.random() < 0.3:
        n = random.choice(edge_cases)
    else:
        n = random.randint(min, max)
    primes = []
    for i in range(2, n+1):
        if is_prime(i):
            primes.append(str(i))
    return f"{n}\n", " ".join(primes)

# ------------------- Editor helpers -------------------
def open_in_editor(path: str):
    """Open file in VS Code (blocking with --wait). Fallback to system opener."""
    ext = os.path.splitext(path)[1].lower()
    # don't overwrite if file exists; we want users to keep their code
    code_cmd = shutil.which("code")
    if code_cmd:
        try:
            subprocess.run([code_cmd, "--wait", path], check=False)
            return "Opened in VS Code."
        except Exception as e:
            return f"❌ Could not open VS Code: {e}"
    try:
        if sys.platform.startswith("win"):
            os.startfile(path)  # type: ignore
            return "Opened with default editor (Windows)."
        elif sys.platform.startswith("darwin"):
            subprocess.Popen(["open", path])
            return "Opened with default editor (macOS)."
        else:
            opener = shutil.which("xdg-open")
            if opener:
                subprocess.Popen([opener, path])
                return "Opened with default editor."
    except Exception as e:
        return f"❌ Could not open editor: {e}"
    return f"📍 Please open the file manually: {path}"

# -------------------- Safer templates + file creation --------------------
def ensure_submission_file(problem, lang_ext, level_name):
    """
    Create a starter submission file per language.
    File will be saved permanently in 'submissions/' with the format:
        <Level>_<EqID>.ext
    Example: Easy_E1.py, Medium_M2.cpp, Hard_H1.java
    If the file already exists, a version suffix (_v2, _v3...) is added.
    """
    # make sure submissions folder exists
    save_dir = os.path.join(os.getcwd(), "submissions")
    os.makedirs(save_dir, exist_ok=True)

    base_name = f"{level_name}_{problem['id']}{lang_ext}"
    path = os.path.join(save_dir, base_name)

    # avoid overwriting old attempts
    counter = 2
    while os.path.exists(path):
        name, ext = os.path.splitext(base_name)
        path = os.path.join(save_dir, f"{name}_v{counter}{ext}")
        counter += 1

    # get template (or fallback)
    template = problem.get("templates", {}).get(lang_ext, None)
    if not template:
        if lang_ext == ".py":
            template = (
                "import sys\n"
                "data = sys.stdin.read().strip().split()\n"
                "if not data:\n"
                "    sys.exit()\n"
                "# Default behaviour: echo tokens (user should replace with real solution)\n"
                "print(' '.join(data))\n"
            )
        elif lang_ext == ".c":
            template = (
                '#include <stdio.h>\n'
                'int main(){\n'
                '    int a,b;\n'
                '    if(scanf("%d %d",&a,&b)==2) printf("%d\\n",a+b);\n'
                '    return 0;\n'
                '}\n'
            )
        elif lang_ext == ".cpp":
            template = (
                '#include <bits/stdc++.h>\n'
                'using namespace std;\n'
                'int main(){ long long a,b; if(cin>>a>>b) cout<<a+b<<\"\\n\"; return 0; }\n'
            )
        elif lang_ext == ".java":
            template = (
                'import java.util.*;\n'
                'public class Submission{\n'
                '  public static void main(String[]args){\n'
                '    Scanner sc=new Scanner(System.in);\n'
                '    if(sc.hasNextInt()){\n'
                '      int a=sc.nextInt(), b=sc.nextInt();\n'
                '      System.out.println(a+b);\n'
                '    }\n'
                '  }\n'
                '}\n'
            )

    # write the new permanent file
    with open(path, "w", encoding="utf-8") as f:
        f.write(template)

    # Helpful feedback for you / the proctor
    print(f"📂 Submission file created: {path}")
    return path


# -------------------- Runner --------------------
import subprocess
import tempfile
import os
import re
import random

RUN_TIMEOUT = 5



# ----------------------------
# Run single code with input
# ----------------------------
def run_code(user_code: str, test_input: str, language: str) -> str:
    """
    Compile (if needed) and run user code in chosen language.
    Accepts language as numeric key ("1","2",...) or name ("python", "c", "cpp", "java").
    Returns program stdout (stripped) or an error message starting with ❌.
    """
    import sys

    # Try numeric -> name map first (these should match LANGUAGES keys)
    lang_map = {
        "1": "python",
        "2": "cpp",
        "3": "c",
        "4": "java"
    }

    lang = language.strip().lower()
    if lang in lang_map:
        lang = lang_map[lang]

    # Find matching LANGUAGES entry (allow numeric key or name or ext)
    cfg = None
    # if user passed a numeric key that exists, prefer that config
    if language in LANGUAGES:
        cfg = LANGUAGES[language]
    else:
        for k, v in LANGUAGES.items():
            if v["name"].lower() == lang or v["ext"].lstrip(".") == lang:
                cfg = v
                break
    if not cfg:
        return f"❌ Language {language} not supported."

    tmpdir = None
    file_path = None

    try:
        # Java needs its source file name == class name
        if cfg.get("ext") == ".java":
            tmpdir = tempfile.mkdtemp()
            file_path = os.path.join(tmpdir, "Submission.java")
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(user_code)

            # compile
            result = subprocess.run(cfg["compile"] + [file_path], capture_output=True, text=True)
            if result.returncode != 0:
                return f"❌ Compilation Error:\n{result.stderr}"

            # run with classpath
            run_cmd = cfg.get("run", ["java"]) + ["-cp", tmpdir, "Submission"]

        else:
            # write source to a temp file with correct suffix
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=cfg["ext"], mode="w", encoding="utf-8")
            tmp.write(user_code)
            tmp.close()
            file_path = tmp.name

            # If this language requires compilation (C/C++)
            if "compile" in cfg and cfg["ext"] in (".c", ".cpp"):
                # Use splitext so we reliably remove the extension
                exe_base = os.path.splitext(file_path)[0]
                exe_path = exe_base
                # On Windows, compiled binary needs .exe suffix
                if os.name == "nt":
                    exe_path = exe_base + ".exe"

                result = subprocess.run(cfg["compile"] + [file_path, "-o", exe_path],
                                        capture_output=True, text=True)
                if result.returncode != 0:
                    return f"❌ Compilation Error:\n{result.stderr}"

                # run the binary (absolute path is fine)
                run_cmd = [exe_path]

            else:
                # Python or interpreted languages: run via python interpreter
                # prefer sys.executable so it uses the current Python
                if cfg.get("ext") == ".py":
                    # Use system python instead of current executable (works after pyinstaller packaging)
                    run_cmd = ["python", file_path]

                else:
                    # fallback: use configured run command if present
                    if cfg.get("run"):
                        run_cmd = cfg["run"] + [file_path]
                    else:
                        return "❌ No run command configured for this language."

        # execute with timeout
        process = subprocess.run(run_cmd, input=test_input, capture_output=True, text=True, timeout=RUN_TIMEOUT)

        if process.returncode != 0:
            return f"❌ Runtime Error:\n{process.stderr}"

        return process.stdout.strip()

    except subprocess.TimeoutExpired:
        return "❌ Time Limit Exceeded"
    except Exception as e:
        return f"❌ Error: {e}"
    finally:
        # cleanup: remove temp source file and compiled exe if present
        try:
            if file_path and os.path.exists(file_path):
                os.remove(file_path)
        except Exception:
            pass
        if tmpdir:
            try:
                shutil.rmtree(tmpdir, ignore_errors=True)
            except Exception:
                pass
        # also attempt to remove the compiled exe if it was created in the same temp directory
        try:
            if 'exe_path' in locals() and os.path.exists(exe_path):
                try:
                    os.remove(exe_path)
                except Exception:
                    pass
        except Exception:
            pass

# ----------------------------
# Output comparison
# ----------------------------
def outputs_match(actual_raw: str, expected_raw: str) -> bool:
    def normalize(s):
        if s is None: return []
        s2 = s.replace("\r\n", "\n").strip()
        if s2 == "": return []
        return re.split(r"\s+", s2)

    def try_num(tok):
        try:
            if "." in tok: return float(tok)
            return int(tok)
        except: return None

    a_tokens, e_tokens = normalize(actual_raw), normalize(expected_raw)
    if len(a_tokens) != len(e_tokens):
        return False

    for at, et in zip(a_tokens, e_tokens):
        an, en = try_num(at), try_num(et)
        if an is not None and en is not None:
            if abs(float(an) - float(en)) > 1e-9:
                return False
        else:
            if at.strip().lower() != et.strip().lower():
                return False
    return True


# ----------------------------
# Run checker with visible + hidden tests
# ----------------------------
def run_checker(problem, lang_name, lang_ext, src_path, lang_key):

    # Read user code from file
    with open(src_path, "r", encoding="utf-8") as f:
        user_code = f.read()

    # Visible tests
    visible_tests = [{**t, "__visible": True} for t in problem.get("visible", [])]

    # Hidden tests
    hidden_tests = []
    hidden_spec = problem.get("hidden")
    if hidden_spec:
        hidden_gen_map = {
            "print_numbers": gen_print_numbers,
            "evenodd": gen_evenodd,
            "sum_array": gen_sum_array,
            "count_even": gen_count_even,
            "remove_duplicates": gen_remove_duplicates,
            "count_vowels": gen_count_vowels,
            "diagonal_sum": gen_diagonal_sum,
            "gladiator_challenge": gen_gladiator_challenge,
        }

        typ = hidden_spec.get("type")
        if typ in hidden_gen_map:
    # remove the 'type' key before unpacking
            cfg = {k: v for k, v in hidden_spec.items() if k != "type"}
            for _ in range(HIDDEN_TESTS_PER_PROBLEM):
                inp, exp = hidden_gen_map[typ](**cfg)
                hidden_tests.append({"input": inp, "expected": exp, "__visible": False})


    # Merge and shuffle
    tests = visible_tests + hidden_tests
    random.shuffle(tests)

    # Run all tests
    for t in tests:
        output = run_code(user_code, t["input"], lang_key)



        # If runtime/compile error
        if output.startswith("❌"):
            if t["__visible"]:
                print(output)
            return False

        # Compare outputs
        if not outputs_match(output, t["expected"]):
            print("❌ Wrong Answer")
            print("Input:\n", t["input"])
            print("Expected:\n", t["expected"])
            print("Got:\n", output)
            return False

    print("✅ Correct Answer!")
    return True

# ------------------------ Game Instructions ------------------------

# ------------------------
# Shared Game Helpers
# ------------------------
import random, pygame, sys, time

def _init_screen(title="Mini Game", w=600, h=400, fullscreen=False):
    pygame.init()
    if fullscreen:
        win = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        win = pygame.display.set_mode((w, h))
    pygame.display.set_caption(title)
    clock = pygame.time.Clock()
    return win, clock

def _gradient_bg(win, top=(30, 30, 60), bottom=(10, 10, 30)):
    """Draw vertical gradient background."""
    width, height = win.get_size()
    for y in range(height):
        ratio = y / height
        r = int(top[0] * (1 - ratio) + bottom[0] * ratio)
        g = int(top[1] * (1 - ratio) + bottom[1] * ratio)
        b = int(top[2] * (1 - ratio) + bottom[2] * ratio)
        pygame.draw.line(win, (r, g, b), (0, y), (width, y))

def _draw_text(win, text, x, y, size=28, color=(255, 255, 255), center=False):
    """Draw text at (x,y). If center=True, center the text at that position."""
    font = _pg.font.SysFont(None, size)
    surf = font.render(text, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    win.blit(surf, rect)


def _spawn_confetti(particles, x, y, n=50):
    """Spawn n confetti particles into the given list at (x,y)."""
    for _ in range(n):
        vx = _random.uniform(-2, 2)
        vy = _random.uniform(-5, -1)
        color = _random.choice([
            (255, 0, 0), 
            (0, 255, 0), 
            (0, 128, 255), 
            (255, 255, 0),
            (255, 105, 180)
        ])
        particles.append([x, y, vx, vy, color, 60])  # (x,y,vx,vy,color,life)


def _confetti(win, particles):
    """Update and draw confetti particles."""
    for p in particles[:]:
        p[0] += p[2]   # x
        p[1] += p[3]   # y
        p[5] -= 1      # life
        if p[5] <= 0:
            particles.remove(p)
            continue
        _pg.draw.circle(win, p[4], (int(p[0]), int(p[1])), 3)


# ------------------------
# Helper Screens
# ------------------------
# ------------------------
# Helper Screens (fixed)
# ------------------------
def wait_for_start(win, clock, title, instructions, wait_time=10):
    """Show game instructions and wait for SPACE to start or until timeout."""
    font = _pg.font.SysFont(None, 28)
    start = time.time()

    while True:
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); _sys.exit()
            if e.type == _pg.KEYDOWN and e.key == _pg.K_SPACE:
                return

        if time.time() - start > wait_time:
            return

        win.fill((0, 0, 0))
        title_txt = font.render(title, True, (255, 255, 0))
        win.blit(title_txt, (20, 20))

        y = 70
        for line in instructions.split("\n"):
            txt = font.render(line, True, (255, 255, 255))
            win.blit(txt, (20, y)); y += 30

        txt2 = font.render("Press SPACE to start (auto in 10s)", True, (200, 200, 200))
        win.blit(txt2, (20, y + 20))
        _pg.display.flip()
        clock.tick(30)


def show_game_over(win, clock, msg="Game Over!"):
    """Show Game Over screen for 5 seconds or until ESC/quit."""
    font = _pg.font.SysFont(None, 40)
    start = time.time()
    while time.time() - start < 5:
        for e in _pg.event.get():
            if e.type == _pg.QUIT: 
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN and e.key == _pg.K_ESCAPE: 
                _pg.display.quit(); return

        win.fill((0, 0, 0))
        txt = font.render(msg, True, (255, 0, 0))
        sub = font.render("Press ESC or close window to exit", True, (200, 200, 200))
        win.blit(txt, (50, 120)); win.blit(sub, (50, 180))
        _pg.display.flip(); clock.tick(30)

# ------------------------ Easy Level Games (with Intro + Game Over) ------------------------

def _game_destiny_ship():
    screen, clock = _init_screen("Save the Destiny - Mountain Blaster", fullscreen=False)
    W, H = screen.get_size()

    wait_for_start(screen, clock,
        "🚀 Save the Destiny!",
        "Press SPACE to thrust & shoot\n"
        "Destroy the tallest mountains\n"
        "Survive for 25 seconds to win!")

    ship = _pg.Rect(W*0.1, H*0.55, 44, 20)
    ship_vel_y = 0.0
    gravity, thrust = 0.4, -8.0
    laser_cd, spawn_timer, score = 0, 0, 0
    mountains, particles = [], []
    survived_time, target_time = 0, 25

    while True:
        dt = clock.tick(60)/1000.0
        survived_time += dt
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN and e.key in (_pg.K_ESCAPE, _pg.K_q):
                _pg.display.quit(); return
        keys = _pg.key.get_pressed()

        # physics & controls
        ship_vel_y += gravity
        if keys[_pg.K_SPACE]:
            ship_vel_y += thrust*dt*10
            if laser_cd <= 0:
                tallest = max(mountains, key=lambda r: r.height, default=None)
                if tallest:
                    _spawn_confetti(particles, tallest.centerx, tallest.top+10, n=20)
                    if tallest.height > 60:
                        new_h = int(tallest.height * 0.7)
                        tallest.y = H - new_h; tallest.height = new_h
                    else:
                        mountains.remove(tallest); score += 10
                laser_cd = 12
        if laser_cd > 0: laser_cd -= 1
        ship.y += int(ship_vel_y)

        # spawn & move mountains
        spawn_timer += 1
        if spawn_timer > 12:
            spawn_timer = 0
            mh = _random.randint(int(H*0.25), int(H*0.85))
            mountains.append(_pg.Rect(W+10, H-mh, _random.randint(35,65), mh))
        for r in mountains[:]:
            r.x -= 5
            if r.right < 0: mountains.remove(r)
            if r.colliderect(ship):
                show_game_over(screen, clock, "💥 CRASHED! The ship was destroyed!")
                _pg.display.quit(); return

        # boundaries
        if ship.top < 0: ship.top, ship_vel_y = 0, 0
        if ship.bottom > H: ship.bottom, ship_vel_y = H, 0

        # draw
        _gradient_bg(screen, (5,10,25), (0,0,0))
        for r in mountains: _pg.draw.rect(screen, (40,180,90), r, border_radius=4)
        _pg.draw.rect(screen, (200,220,255), ship, border_radius=6)
        _draw_text(screen, f"Score: {score}", 20, 20, 28)
        _draw_text(screen, f"Survive: {int(target_time-survived_time)}s", 20, 52, 28)
        _confetti(screen, particles)
        _pg.display.flip()

        # win check
        if survived_time >= target_time:
            show_game_over(screen, clock, "✅ DESTINY SAVED! You survived!")
            _pg.display.quit(); return


def _game_thor():
    screen, clock = _init_screen("Thor's Hammer - Guide to Light", fullscreen=False)
    W, H = screen.get_size()

    wait_for_start(screen, clock,
        "⚡ Thor’s Hammer",
        "Use arrow keys to move\n"
        "Avoid obstacles\n"
        "Reach the glowing light!")

    thor = _pg.Rect(W*0.1, H*0.8, 36, 36)
    light = _pg.Rect(W*0.8, H*0.15, 36, 36)
    obstacles = []
    for i in range(8):
        r = _pg.Rect(_random.randint(200,W-200), _random.randint(100,H-200), 100, 20)
        obstacles.append([r, _random.choice([-2,2]), _random.choice([-2,2])])

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN and e.key in (_pg.K_ESCAPE, _pg.K_q):
                _pg.display.quit(); return
        keys = _pg.key.get_pressed()
        thor.x += (keys[_pg.K_RIGHT]-keys[_pg.K_LEFT])*6
        thor.y += (keys[_pg.K_DOWN]-keys[_pg.K_UP])*6
        thor.clamp_ip(screen.get_rect())

        for ob in obstacles:
            r, dx, dy = ob; r.x += dx; r.y += dy
            if r.left<0 or r.right>W: ob[1]*=-1
            if r.top<0 or r.bottom>H: ob[2]*=-1
            if thor.colliderect(r):
                show_game_over(screen, clock, "💥 You were hit! Mjölnir failed!")
                _pg.display.quit(); return

        if thor.colliderect(light):
            show_game_over(screen, clock, "⚡ MJÖLNIR EMPOWERED! You win!")
            _pg.display.quit(); return

        _gradient_bg(screen, (10,10,35), (0,0,10))
        for r,_,_ in obstacles: _pg.draw.rect(screen, (200,70,70), r, border_radius=6)
        _pg.draw.rect(screen, (200,230,255), light, border_radius=8)
        _pg.draw.rect(screen, (210,210,210), thor, border_radius=8)
        _pg.display.flip()


def _game_treasure():
    screen, clock = _init_screen("Treasure Hunter - No Revisits!", fullscreen=False)
    W,H = screen.get_size(); cols,rows = 12,8; cw,ch=W//cols,H//rows

    wait_for_start(screen, clock,
        "💰 Treasure Hunter",
        "Arrow keys to move\nCollect gold\nDo not revisit a cell!")

    grid = [[_random.choice([0,1,2,3,5]) for _ in range(cols)] for __ in range(rows)]
    px,py,score,visited = 1,rows-2,0,set()

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type==_pg.QUIT:
                _pg.display.quit(); return
            if e.type==_pg.KEYDOWN:
                if e.key in (_pg.K_ESCAPE,_pg.K_q): _pg.display.quit(); return
                dx,dy=0,0
                if e.key==_pg.K_LEFT:dx=-1
                if e.key==_pg.K_RIGHT:dx=1
                if e.key==_pg.K_UP:dy=-1
                if e.key==_pg.K_DOWN:dy=1
                if dx or dy:
                    nx,ny=px+dx,py+dy
                    if (nx,ny) in visited:
                        show_game_over(screen, clock, f"❌ Revisited cell! Gold: {score}")
                        _pg.display.quit(); return
                    if 0<=nx<cols and 0<=ny<rows:
                        visited.add((px,py)); px,py=nx,ny; score+=grid[py][px]; grid[py][px]=0

        _gradient_bg(screen,(10,25,10),(0,0,0))
        for r in range(rows):
            for c in range(cols):
                rect=_pg.Rect(c*cw,r*ch,cw,ch)
                if grid[r][c]>0: _pg.draw.circle(screen,(255,215,0),rect.center,8)
        _pg.draw.rect(screen,(70,120,220),_pg.Rect(px*cw,py*ch,cw,ch))
        _draw_text(screen,f"Gold: {score}",20,20,36)
        _pg.display.flip()

        if sum(sum(row) for row in grid)==0:
            show_game_over(screen, clock, f"🏆 All gold collected! Total: {score}")
            _pg.display.quit(); return


def _game_closest_zero():
    screen, clock = _init_screen("Closest to Zero - Temperature Pick", fullscreen=False)
    W,H=screen.get_size()
    temps=[_random.randint(-25,25) or _random.choice([-1,1]) for _ in range(12)]
    sel=0; start=time.time(); limit=20

    wait_for_start(screen, clock,
        "❄ Closest to Zero",
        "Left/Right to select\nENTER to choose\nPick the temperature closest to 0!")

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type==_pg.QUIT:
                _pg.display.quit(); return
            if e.type==_pg.KEYDOWN:
                if e.key in (_pg.K_ESCAPE,_pg.K_q):
                    _pg.display.quit(); return
                if e.key==_pg.K_LEFT:sel=max(0,sel-1)
                if e.key==_pg.K_RIGHT:sel=min(len(temps)-1,sel+1)
                if e.key in (_pg.K_RETURN,_pg.K_SPACE):
                    ci=min(range(len(temps)), key=lambda i:(abs(temps[i]),-temps[i]))
                    if sel==ci:
                        show_game_over(screen, clock,"✅ Correct! Closest to zero!")
                    else:
                        show_game_over(screen, clock,f"❌ Wrong! Closest was {temps[ci]}")
                    _pg.display.quit(); return

        if time.time()-start>limit:
            ci=min(range(len(temps)), key=lambda i:(abs(temps[i]),-temps[i]))
            show_game_over(screen, clock,f"⏰ Time up! Closest was {temps[ci]}")
            _pg.display.quit(); return

        _gradient_bg(screen,(8,8,28),(0,0,0))
        for i,t in enumerate(temps):
            x=(i+1)*W//(len(temps)+1)
            color=(80,180,255) if t>=0 else (255,120,120)
            _pg.draw.rect(screen,color,(x-15,H//2-abs(t)*5,30,abs(t)*5))
            _draw_text(screen,str(t),x,H//2+40,22,(230,230,230),center=True)
        sx=(sel+1)*W//(len(temps)+1)
        _pg.draw.polygon(screen,(255,255,255),[(sx,H-40),(sx-16,H-12),(sx+16,H-12)])
        _draw_text(screen,f"Time: {int(limit-(time.time()-start))}",20,20,30)
        _pg.display.flip()

# -------------------------
# Medium & Hard reward games
# -------------------------

def _game_spoon_ep1():
    """M1 - There Is No Spoon - Episode 1 (right/down neighbor linking)"""
    screen, clock = _init_screen("There Is No Spoon - Ep.1", fullscreen=False)
    W, H = screen.get_size()
    cols, rows = 10, 6
    cell_w, cell_h = W // cols, H // (rows + 2)
    grid = [[0]*cols for _ in range(rows)]
    # seed nodes (~25%)
    for r in range(rows):
        for c in range(cols):
            if _random.random() < 0.25:
                grid[r][c] = 1

    def right_neighbor(rr, cc):
        for nc in range(cc+1, cols):
            if grid[rr][nc] == 1: return (rr, nc)
        return None

    def down_neighbor(rr, cc):
        for nr in range(rr+1, rows):
            if grid[nr][cc] == 1: return (nr, cc)
        return None

    # count goal links
    goal_links = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == 1:
                if right_neighbor(r, c): goal_links += 1
                if down_neighbor(r, c): goal_links += 1

    links = set()
    selected = None

    wait_for_start(
        screen, clock,
        "There Is No Spoon - Ep.1",
        "Click a node, then click its RIGHT or DOWN neighbor to link.\nForm all valid right/down links to solve!"
    )

    def cell_rect(rr, cc):
        return _pg.Rect(cc*cell_w, (rr+1)*cell_h, cell_w, cell_h)

    def node_at_pos(mx, my):
        rr = (my // cell_h) - 1
        cc = mx // cell_w
        if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] == 1:
            return (rr, cc)
        return None

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN and e.key in (_pg.K_ESCAPE, _pg.K_q):
                _pg.display.quit(); return
            if e.type == _pg.MOUSEBUTTONDOWN and e.button == 1:
                pos = node_at_pos(*e.pos)
                if pos:
                    if selected is None:
                        selected = pos
                    else:
                        a = selected; b = pos; selected = None
                        # allow only right/down neighbor sequence (B strictly to the right or below)
                        if (a[0] == b[0] and b[1] > a[1]) or (a[1] == b[1] and b[0] > a[0]):
                            # ensure no other node between a and b (episode1 rule)
                            valid = True
                            if a[0] == b[0]:
                                for cc in range(a[1]+1, b[1]):
                                    if grid[a[0]][cc] == 1:
                                        valid = False; break
                            else:
                                for rr in range(a[0]+1, b[0]):
                                    if grid[rr][a[1]] == 1:
                                        valid = False; break
                            if valid:
                                link = tuple(sorted([a, b]))
                                links.add(link)

        # draw
        _gradient_bg(screen, (12,12,24), (0,0,0))
        for r in range(rows+1):
            _pg.draw.line(screen, (40,40,60), (0, (r+1)*cell_h), (W, (r+1)*cell_h), 1)
        for c in range(cols+1):
            _pg.draw.line(screen, (40,40,60), (c*cell_w, cell_h), (c*cell_w, H - cell_h), 1)

        for r in range(rows):
            for c in range(cols):
                rect = cell_rect(r,c)
                if grid[r][c] == 1:
                    _pg.draw.circle(screen, (220,220,255), rect.center, min(cell_w,cell_h)//4)

        for (a,b) in links:
            ax, ay = cell_rect(*a).center
            bx, by = cell_rect(*b).center
            _pg.draw.line(screen, (120,200,120), (ax,ay), (bx,by), 4)

        if selected:
            sx, sy = cell_rect(*selected).center
            _pg.draw.circle(screen, (255,215,0), (sx, sy), 8)

        _draw_text(screen, f"Links: {len(links)}/{goal_links}", 16, 12, 28)
        _pg.display.flip()

        if len(links) >= goal_links and goal_links>0:
            show_game_over(screen, clock, "✅ All valid links formed! Well done.")
            _pg.display.quit(); return
        # if no nodes present, also end gracefully
        if goal_links == 0:
            show_game_over(screen, clock, "No nodes placed — mission trivial.")
            _pg.display.quit(); return


def _game_mayan_apocalypse():
    """M2 - Mayan numerals decode (type base-10 value)"""
    screen, clock = _init_screen("Mayan Numerals - Decode", fullscreen=False)
    W, H = screen.get_size()

    def rand_digit():
        return _random.randint(0, 19)

    digits = [rand_digit() for _ in range(3)]  # low, mid, high
    value10 = digits[0] + 20*digits[1] + 400*digits[2]
    user_input = ""

    wait_for_start(
        screen, clock,
        "Mayan Numerals",
        "Each column is a base-20 digit (bottom=least significant).\nBars=5, Dots=1, Shell=0. Type the base-10 value and press ENTER."
    )

    def draw_digit(x, y, val):
        if val == 0:
            _pg.draw.circle(screen, (180,200,220), (x,y), 16, 3)
            _pg.draw.circle(screen, (180,200,220), (x,y), 6)
            return
        bars = val // 5
        dots = val % 5
        for i in range(bars):
            _pg.draw.rect(screen, (220,190,120), _pg.Rect(x-24, y - 20*i, 48, 8), border_radius=3)
        for i in range(dots):
            _pg.draw.circle(screen, (230,230,255), (x - 18 + i*18, y - 24 - bars*20), 6)

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN:
                if e.key in (_pg.K_ESCAPE, _pg.K_q):
                    _pg.display.quit(); return
                if e.key == _pg.K_RETURN:
                    try:
                        if int(user_input) == value10:
                            show_game_over(screen, clock, "✅ Correct! Apocalypse averted!")
                        else:
                            show_game_over(screen, clock, f"❌ Wrong! Value was {value10}")
                        _pg.display.quit(); return
                    except:
                        pass
                elif e.key == _pg.K_BACKSPACE:
                    user_input = user_input[:-1]
                else:
                    ch = e.unicode
                    if ch.isdigit() and len(user_input) < 9:
                        user_input += ch

        _gradient_bg(screen, (5,10,25), (0,0,0))
        _draw_text(screen, "Decode the Mayan number (base-10):", 20, 20, 28)
        xs = [W//4, W//2, 3*W//4]
        ys = [H//2 - 100, H//2 - 20, H//2 + 60]
        for x,y,d in zip(xs, ys, [digits[2], digits[1], digits[0]]):
            draw_digit(x, y, d)

        _draw_text(screen, f"Your answer: {user_input}", 20, 60, 28)
        _pg.display.flip()


def _game_lifeform_wars():
    """M3 - Lifeform Wars (simple neighbour-conquest sim)"""
    screen, clock = _init_screen("Lifeform Wars - Frontier Conquest", fullscreen=False)
    W, H = screen.get_size()
    cols, rows = 18, 12
    cw, ch = W // cols, H // rows

    species = [1,2,3,4]
    colors = {0:(30,30,40),1:(240,80,80),2:(90,200,120),3:(80,160,240),4:(240,210,80)}
    grid = [[0]*cols for _ in range(rows)]
    for s in species:
        for _ in range(10):
            r = _random.randrange(rows); c = _random.randrange(cols); grid[r][c] = s

    day = 0
    limit_days = 50
    fast = False

    wait_for_start(
        screen, clock,
        "Lifeform Wars",
        "Simulation of frontier wars: each day neighbors attack and expand.\nPress SPACE to toggle fast-forward."
    )

    def step():
        nonlocal grid, day
        day += 1
        newg = [row[:] for row in grid]
        for r in range(rows):
            for c in range(cols):
                cnt = {s:0 for s in species}
                for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                    rr,cc = r+dr, c+dc
                    if 0 <= rr < rows and 0 <= cc < cols:
                        s = grid[rr][cc]
                        if s != 0:
                            cnt[s] += 1
                maxv = max(cnt.values())
                if maxv > 0:
                    winners = [s for s,v in cnt.items() if v == maxv]
                    win = winners[0] if len(winners)==1 else _random.choice(winners)
                    newg[r][c] = win
        grid = newg

    while True:
        clock.tick(60)
        for e in _pg.event.get():
            if e.type == _pg.QUIT:
                _pg.display.quit(); return
            if e.type == _pg.KEYDOWN:
                if e.key in (_pg.K_ESCAPE, _pg.K_q):
                    _pg.display.quit(); return
                if e.key == _pg.K_SPACE:
                    fast = not fast

        step()
        if fast:
            for _ in range(3): step()

        _gradient_bg(screen, (10,10,18), (0,0,0))
        for r in range(rows):
            for c in range(cols):
                _pg.draw.rect(screen, colors[grid[r][c]], _pg.Rect(c*cw, r*ch, cw-1, ch-1), border_radius=2)
        _draw_text(screen, f"Day {day}/{limit_days}", 10, 10, 28)
        _pg.display.flip()

        if day >= limit_days:
            tally = {s:0 for s in species}
            for r in range(rows):
                for c in range(cols):
                    if grid[r][c] in species:
                        tally[grid[r][c]] += 1
            win_s = max(tally, key=tally.get)
            show_game_over(screen, clock, f"🏁 War ends — Species {win_s} dominates!")
            _pg.display.quit(); return


def _game_gladiator_challenge():
    """H1 - Gladiator’s Challenge (combo style short phases)"""
    screen, clock = _init_screen("Gladiator's Challenge - Final", fullscreen=False)
    W, H = screen.get_size()

    wait_for_start(
        screen, clock,
        "Gladiator's Challenge",
        "Three quick phases: 1) Reflex  2) Decode  3) War bet\nComplete all phases in sequence."
    )

    # Phase 1: short survive (reduced from Easy destiny)
    def phase1():
        ship = _pg.Rect(W*0.1, H*0.55, 44, 20)
        gravity, thrust = 0.4, -8.0
        vel_y, mountains, particles = 0.0, [], []
        laser_cd, spawn = 0, 0
        timer, target = 0.0, 8.0
        while True:
            dt = clock.tick(60)/1000.0
            timer += dt
            for e in _pg.event.get():
                if e.type == _pg.QUIT: _pg.display.quit(); return False
                if e.type == _pg.KEYDOWN and e.key in (_pg.K_ESCAPE, _pg.K_q): _pg.display.quit(); return False
            keys = _pg.key.get_pressed()
            vel_y += gravity
            if keys[_pg.K_SPACE] and mountains:
                vel_y += thrust*dt*10
                if laser_cd <= 0:
                    tallest = max(mountains, key=lambda r:r.height)
                    _spawn_confetti(particles, tallest.centerx, tallest.top+10, n=16)
                    if tallest.height > 60:
                        nh = int(tallest.height*0.7)
                        tallest.y = H - nh; tallest.height = nh
                    else:
                        mountains.remove(tallest)
                    laser_cd = 12
            if laser_cd>0: laser_cd -= 1
            ship.y += int(vel_y)

            spawn += 1
            if spawn > 12:
                spawn = 0
                mh = _random.randint(int(H*0.25), int(H*0.85))
                mountains.append(_pg.Rect(W+10, H-mh, _random.randint(35,65), mh))
            for r in mountains[:]:
                r.x -= 5
                if r.right < 0: mountains.remove(r)
                if r.colliderect(ship):
                    show_game_over(screen, clock, "💥 You crashed in Phase 1!")
                    return False

            if ship.top < 0: ship.top = 0
            if ship.bottom > H: ship.bottom = H

            _gradient_bg(screen,(5,10,25),(0,0,0))
            for r in mountains: _pg.draw.rect(screen,(40,180,90), r, border_radius=4)
            _pg.draw.rect(screen,(200,220,255), ship, border_radius=6)
            _draw_text(screen, f"P1 Survive: {int(target-timer)}s", 20, 20, 28)
            _confetti(screen, particles)
            _pg.display.flip()

            if timer >= target: return True

    # Phase 2: quick mayan decode (reduced)
    def phase2():
        def rand_digit(): return _random.randint(0,19)
        digits = [rand_digit(), rand_digit(), rand_digit()]
        val = digits[0] + 20*digits[1] + 400*digits[2]
        user = ""; start = time.time(); limit = 12
        def draw_digit(x,y,d):
            if d==0:
                _pg.draw.circle(screen,(180,200,220),(x,y),16,3); _pg.draw.circle(screen,(180,200,220),(x,y),6); return
            bars, dots = d//5, d%5
            for i in range(bars): _pg.draw.rect(screen,(220,190,120),_pg.Rect(x-24,y-20*i,48,8), border_radius=3)
            for i in range(dots): _pg.draw.circle(screen,(230,230,255),(x-18 + i*18, y - 24 - bars*20), 6)

        while True:
            clock.tick(60)
            for e in _pg.event.get():
                if e.type == _pg.QUIT: _pg.display.quit(); return False
                if e.type == _pg.KEYDOWN:
                    if e.key in (_pg.K_ESCAPE,_pg.K_q): _pg.display.quit(); return False
                    if e.key == _pg.K_RETURN:
                        try:
                            if int(user) == val: return True
                            else: show_game_over(screen, clock, f"❌ Phase 2 wrong! ({val})"); return False
                        except: pass
                    elif e.key == _pg.K_BACKSPACE: user = user[:-1]
                    else:
                        ch = e.unicode
                        if ch.isdigit() and len(user)<9: user += ch
            if time.time() - start > limit:
                show_game_over(screen, clock, f"⏰ Phase 2 time up! ({val})"); return False

            _gradient_bg(screen,(12,6,18),(0,0,0))
            _draw_text(screen, "Phase 2: Decode base-10", 20, 20, 28)
            xs = [W//4, W//2, 3*W//4]; ys = [H//2 - 100, H//2 - 20, H//2 + 60]
            for x,y,d in zip(xs, ys, [digits[2], digits[1], digits[0]]): draw_digit(x,y,d)
            _draw_text(screen, f"Your answer: {user}", 20, 60, 28)
            _draw_text(screen, f"Time: {int(limit-(time.time()-start))}", 20, 90, 24)
            _pg.display.flip()

    # Phase 3: short war betting (reduced)
    def phase3():
        cols, rows = 14, 8
        cw, ch = W//cols, H//rows
        species = [1,2,3,4]
        colors = {0:(30,30,40),1:(240,80,80),2:(90,200,120),3:(80,160,240),4:(240,210,80)}
        grid = [[0]*cols for _ in range(rows)]
        for s in species:
            for _ in range(6):
                r=_random.randrange(rows); c=_random.randrange(cols); grid[r][c]=s

        bet = 1; choosing = True; start = time.time(); limit = 10
        while choosing:
            clock.tick(60)
            for e in _pg.event.get():
                if e.type == _pg.QUIT: _pg.display.quit(); return False
                if e.type == _pg.KEYDOWN:
                    if e.key in (_pg.K_ESCAPE,_pg.K_q): _pg.display.quit(); return False
                    if e.key == _pg.K_LEFT: bet = 1 if bet == 4 else bet-1
                    if e.key == _pg.K_RIGHT: bet = 4 if bet == 1 else bet+1
                    if e.key in (_pg.K_RETURN,_pg.K_SPACE): choosing = False
            if time.time()-start>limit: choosing=False
            _gradient_bg(screen,(10,10,18),(0,0,0))
            _draw_text(screen,"Phase 3: Bet winner species (1..4)",20,20,28)
            _draw_text(screen,f"Your bet: {bet}",20,60,28)
            _pg.display.flip()

        def step_grid(g):
            newg=[row[:] for row in g]
            for r in range(rows):
                for c in range(cols):
                    cnt={s:0 for s in species}
                    for dr,dc in ((1,0),(-1,0),(0,1),(0,-1)):
                        rr,cc = r+dr, c+dc
                        if 0<=rr<rows and 0<=cc<cols and g[rr][cc]!=0:
                            cnt[g[rr][cc]]+=1
                    mv=max(cnt.values())
                    if mv>0:
                        winners=[s for s,v in cnt.items() if v==mv]
                        newg[r][c]=_random.choice(winners)
            return newg

        days = 12
        for day in range(days):
            clock.tick(60)
            grid = step_grid(grid)
            _gradient_bg(screen,(10,10,18),(0,0,0))
            for r in range(rows):
                for c in range(cols):
                    _pg.draw.rect(screen, colors[grid[r][c]], _pg.Rect(c*cw, r*ch, cw-1, ch-1), border_radius=2)
            _draw_text(screen, f"Simulating... Day {day+1}/{days}", 20, 20, 28)
            _pg.display.flip()

        tally={s:0 for s in species}
        for r in range(rows):
            for c in range(cols):
                if grid[r][c] in species: tally[grid[r][c]] += 1
        winner = max(tally, key=tally.get)
        if winner == bet:
            show_game_over(screen, clock, f"🏆 Correct bet! Winner: {winner}")
            return True
        else:
            show_game_over(screen, clock, f"❌ Wrong bet! Winner: {winner}")
            return False

    # run phases sequentially
    if not phase1(): _pg.display.quit(); return
    if not phase2(): _pg.display.quit(); return
    if not phase3(): _pg.display.quit(); return

    show_game_over(screen, clock, "🎉 Gladiator Challenge cleared!")
    _pg.display.quit(); return


# ----------------------------
# GAME LAUNCHER BASED ON PROBLEM
# ----------------------------
def play_game_for_problem(problem_id):
    """Launches a specific game depending on the problem solved."""
    mapping = {
        # Easy
        "E1": _game_destiny_ship,
        "E2": _game_thor,
        "E3": _game_treasure,
        "E4": _game_closest_zero,

        # Medium
        "M1": _game_spoon_ep1,            # There Is No Spoon - Episode 1
        "M2": _game_mayan_apocalypse,     # Mayan numerals decode
        "M3": _game_lifeform_wars,        # Lifeform frontier wars

        # Hard (Gladiator's Challenge)
        "H1": _game_gladiator_challenge,
    }

    game_func = mapping.get(problem_id)
    if game_func:
        game_func()
    else:
        print("🎮 No specific game assigned for", problem_id, " — skipping reward.")

#-------------------- Reward launcher --------------------
def launch_game():
    """
    Try to launch a small reward game if pygame is available.
    If pygame is not installed or fails, print a reward message.
    """
    if pygame is None:
        print("\n🎉 (Install pygame to play reward games. Running without GUI reward.)")
        return

    try:
        # A very small demo game — 8 seconds of simple animation — non-blocking for graders.
        pygame.init()
        screen = pygame.display.set_mode((480, 240))
        pygame.display.set_caption("Reward — You solved it!")
        clock = pygame.time.Clock()
        font = pygame.font.SysFont(None, 28)
        start = time.time()
        x = 0
        while time.time() - start < 8:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
            screen.fill((30, 30, 60))
            txt = font.render("🎉 Congrats! Enjoy your reward!", True, (255, 255, 255))
            screen.blit(txt, (20, 40))
            pygame.draw.circle(screen, (255, 215, 0), (40 + (x % 400), 150), 20)
            x += 6
            pygame.display.flip()
            clock.tick(60)
        pygame.quit()
    except Exception as e:
        try:
            pygame.quit()
        except:
            pass
        print("🎉 Reward (couldn't run pygame):", e)

# -------------------- Terminal UI --------------------
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def banner():
    print("="*70)
    print("              WELCOME TO CODE GLADIATORS".center(70))
    print("="*70)

def prompt(msg="> "):
    try:
        return input(msg)
    except EOFError:
        return ""

# -------------------- Main flow (preserve UI & sequence) --------------------
def main():
    clear(); banner()
    user_id = prompt("Enter your ID: ").strip() or "guest"
    name = prompt("Enter your Name: ").strip() or "Gladiator"
    print(f"\nHello {name} (ID: {user_id})\n")

    while True:
        # ---- Language Selection ----
        print("Select your language:")
        for k, v in LANGUAGES.items():
            print(f" {k}. {v['name']}")
        print(" 0. Exit")
        ch = prompt("Choice: ").strip()
        if ch == "0":
            print("Goodbye! 👋")
            break
        if ch not in LANGUAGES:
            print("Invalid choice.\n")
            continue

        lang_conf = LANGUAGES[ch]
        lang_name = lang_conf["name"]
        lang_ext = lang_conf["ext"]
        lang_key = ch.lower()

        # ---- Level Selection ----
        while True:
            clear(); banner()
            print(f"Language: {lang_name}\n")
            levels = list(PROBLEMS.keys())
            for i, lvl in enumerate(levels, 1):
                print(f" {i}. {lvl}")
            print(" 0. Back (change language)")
            lc = prompt("Select Level: ").strip()
            if lc == "0":
                break
            if not lc.isdigit() or not (1 <= int(lc) <= len(levels)):
                print("Invalid level.\n"); time.sleep(0.6); continue

            level = levels[int(lc) - 1]
            problems = PROBLEMS[level]

            # ensure attempt_log entry for this level exists
            if level not in attempt_log:
                attempt_log[level] = {}

            # ---- Sequential Problems ----
            idx = 0
            while idx < len(problems):
                prob = problems[idx]

                # Initialize attempt record for this problem (fresh, inside loop)
                if prob["id"] not in attempt_log[level]:
                    attempt_log[level][prob["id"]] = {
                        "title": prob.get("title", ""),
                        "attempts": 0,
                        "status": "Unsolved"
                    }

                clear(); banner()
                print(f"Level: {level}   Problem {prob['id']}: {prob.get('title','')}\n")
                print(prob.get("description", ""))
                print("-" * 70)

                # prepare submission file
                src_path = ensure_submission_file(prob, lang_ext, level)

                info = open_in_editor(src_path)
                print(info)
                print("Edit your solution. Save in the editor, then return here.")
                prompt("Press Enter to run your code...")

                # run checker (visible + hidden tests)
                passed = run_checker(prob, lang_name, lang_ext, src_path, lang_key)

                if passed:
                    # mark solved
                    attempt_log[level][prob["id"]]["attempts"] += 1
                    attempt_log[level][prob["id"]]["status"] = "Solved"

                    print("\n🎉 Congratulations! You solved it!\n")
                    print("\n🎁 Reward unlocked: Random Game!\n")
                    play_game_for_problem(prob["id"])

                    idx += 1
                    if idx < len(problems):
                        print("\nNext problem unlocking...\n")
                        time.sleep(0.8)
                    else:
                        print("\n✅ Completed all problems in this level!")
                        time.sleep(0.8)

                        # ---- Judging Summary (fresh from PROBLEMS[level]) ----
                        clear()
                        print(f"Level Judging Criteria: {level}")
                        print(f"ID: {user_id}")
                        print(f"Name: {name}")
                        print("-" * 60)
                        for p in problems:
                            pid = p["id"]
                            title = p.get("title", "")
                            desc = p.get("description", "")
                            pdata = attempt_log[level].get(pid, {"attempts": 0, "status": "Unsolved"})
                            print(f"Problem {pid} ({title}): Attempts = {pdata['attempts']} | Status = {pdata['status']}")
                            print(f"  Q: {desc}\n")
                        print("-" * 60)

                        nxt = prompt("\nChoose next step: [1] Next Level  [2] Change Language  [3] Exit : ").strip()
                        if nxt == "1":
                            break   # go to level selection loop (next level)
                        elif nxt == "2":
                            level = None
                            break
                        else:
                            print("Thanks for playing! 👋")
                            return

                else:
                    # failed attempt: increment attempt counter and show options
                    attempt_log[level][prob["id"]]["attempts"] += 1

                    print("\nOptions: [1] Retry same problem  [2] Pick another problem  [3] Skip this problem  [4] Complete level  [5] Change level")
                    act = prompt("Choice: ").strip()

                    if act == "1":
                        continue

                    elif act == "2":
                        print("\nAvailable problems:")
                        for i, p in enumerate(problems, 1):
                            print(f" {i}. {p['id']} - {p.get('title','')}")
                        sel = prompt("Enter problem number (or Enter to stay): ").strip()
                        if sel.isdigit() and 1 <= int(sel) <= len(problems):
                            idx = int(sel) - 1
                        continue

                    elif act == "3":
                        # skip this single problem
                        attempt_log[level][prob["id"]]["status"] = "Skipped"
                        idx += 1
                        continue

                    elif act == "4":
                        # COMPLETE LEVEL: mark all remaining as Skipped and show summary
                        for j in range(idx, len(problems)):
                            pid = problems[j]["id"]
                            if pid not in attempt_log[level]:
                                attempt_log[level][pid] = {
                                    "title": problems[j].get("title", ""),
                                    "attempts": 0,
                                    "status": "Skipped"
                                }
                            else:
                                attempt_log[level][pid]["status"] = "Skipped"

                        # immediate fresh summary
                        clear()
                        print(f"Level Judging Criteria: {level}")
                        print(f"ID: {user_id}")
                        print(f"Name: {name}")
                        print("-" * 60)
                        for p in problems:
                            pid = p["id"]
                            title = p.get("title", "")
                            desc = p.get("description", "")
                            pdata = attempt_log[level].get(pid, {"attempts": 0, "status": "Unsolved"})
                            print(f"Problem {pid} ({title}): Attempts = {pdata['attempts']} | Status = {pdata['status']}")
                            print(f"  Q: {desc}\n")
                        print("-" * 60)
                        prompt("\nPress Enter to continue...")
                        idx = len(problems)  # exit the problems loop
                        break

                    else:
                        # change level / unexpected -> break to level select
                        break

            # if user chose to change language after finishing a level
            if level is None:
                break

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting. Bye!")
    # pause so double-clicked windows don't vanish immediately
    try:
        input("\nPress Enter to exit...")
    except Exception:
        pass
