import os

input_file = os.path.join(os.path.dirname(__file__), "test_input.c")

keywords = {
    "auto",
    "break",
    "case",
    "char",
    "const",
    "continue",
    "default",
    "do",
    "double",
    "else",
    "enum",
    "extern",
    "float",
    "for",
    "goto",
    "if",
    "int",
    "long",
    "register",
    "return",
    "short",
    "signed",
    "sizeof",
    "static",
    "struct",
    "switch",
    "typedef",
    "union",
    "unsigned",
    "void",
    "volatile",
    "while",
}

delimiters = set("(){}[];,")

multi_ops = {
    "++": "INC_DEC_OP",
    "--": "INC_DEC_OP",
    "+=": "ASSIGNMENT_OP",
    "-=": "ASSIGNMENT_OP",
    "*=": "ASSIGNMENT_OP",
    "/=": "ASSIGNMENT_OP",
    "%=": "ASSIGNMENT_OP",
    "&=": "ASSIGNMENT_OP",
    "|=": "ASSIGNMENT_OP",
    "^=": "ASSIGNMENT_OP",
    "<<=": "ASSIGNMENT_OP",
    ">>=": "ASSIGNMENT_OP",
    ">=": "RELATIONAL_OP",
    "<=": "RELATIONAL_OP",
    "==": "RELATIONAL_OP",
    "!=": "RELATIONAL_OP",
    "&&": "LOGICAL_OP",
    "||": "LOGICAL_OP",
    "<<": "BITWISE_OP",
    ">>": "BITWISE_OP",
}

single_ops = {
    "+": "ARITHMETIC_OP",
    "-": "ARITHMETIC_OP",
    "*": "ARITHMETIC_OP",
    "/": "ARITHMETIC_OP",
    "%": "ARITHMETIC_OP",
    ">": "RELATIONAL_OP",
    "<": "RELATIONAL_OP",
    "!": "LOGICAL_OP",
    "&": "BITWISE_OP",
    "|": "BITWISE_OP",
    "^": "BITWISE_OP",
    "~": "BITWISE_OP",
    "=": "ASSIGNMENT_OP",
}

tokens = []
errors = []
symbol_table = {}

stats = {
    "Keywords": 0,
    "Identifiers": 0,
    "Integer Constants": 0,
    "Float Constants": 0,
    "Character Constants": 0,
    "String Constants": 0,
    "Arithmetic Operators": 0,
    "Relational Operators": 0,
    "Logical Operators": 0,
    "Bitwise Operators": 0,
    "Assignment Operators": 0,
    "Increment/Decrement Operators": 0,
    "Delimiters": 0,
}


def add_token(token_type, lexeme, line_no):
    tokens.append((token_type, lexeme))

    if token_type == "KEYWORD":
        stats["Keywords"] += 1
    elif token_type == "IDENTIFIER":
        stats["Identifiers"] += 1
        if lexeme not in symbol_table:
            symbol_table[lexeme] = [1, line_no]
        else:
            symbol_table[lexeme][0] += 1
    elif token_type == "INTEGER_CONST":
        stats["Integer Constants"] += 1
    elif token_type == "FLOAT_CONST":
        stats["Float Constants"] += 1
    elif token_type == "CHARACTER_CONST":
        stats["Character Constants"] += 1
    elif token_type == "STRING_CONST":
        stats["String Constants"] += 1
    elif token_type == "ARITHMETIC_OP":
        stats["Arithmetic Operators"] += 1
    elif token_type == "RELATIONAL_OP":
        stats["Relational Operators"] += 1
    elif token_type == "LOGICAL_OP":
        stats["Logical Operators"] += 1
    elif token_type == "BITWISE_OP":
        stats["Bitwise Operators"] += 1
    elif token_type == "ASSIGNMENT_OP":
        stats["Assignment Operators"] += 1
    elif token_type == "INC_DEC_OP":
        stats["Increment/Decrement Operators"] += 1
    elif token_type == "DELIMITER":
        stats["Delimiters"] += 1


def scan_identifier(line, i, line_no):
    start = i
    while i < len(line) and (line[i].isalnum() or line[i] == "_"):
        i += 1

    word = line[start:i]
    if word in keywords:
        add_token("KEYWORD", word, line_no)
    else:
        add_token("IDENTIFIER", word, line_no)
    return i


def scan_number(line, i, line_no):
    start = i
    dot_count = 0

    # check if line starts with 0x or 0X for hexadecimal
    if line[i] == "0" and i + 1 < len(line) and line[i + 1] in "xX":
        i += 2  # skip the 0x or 0X
        while i < len(line) and (line[i].isdigit() or line[i].lower() in "abcdef"):
            i += 1

        lexeme = line[start:i]

        # if the length is 2 only
        # if if contains invalid character / non hex character after 0x/0X
        # then considered as error
        if len(lexeme) == 2 or (
            i < len(line) and (line[i].isalpha() or line[i] == "_")
        ):
            while i < len(line) and (line[i].isalnum() or line[i] in "_."):
                i += 1
            errors.append((line_no, line[start:i], "Invalid numeric format"))
        else:
            add_token("INTEGER_CONST", lexeme, line_no)
        return i

    while i < len(line) and (line[i].isdigit() or line[i] == "."):
        if line[i] == ".":
            dot_count += 1
        i += 1

    # ensure there is no letter following the number
    if i < len(line) and (line[i].isalpha() or line[i] == "_"):
        while i < len(line) and (line[i].isalnum() or line[i] in "_."):
            i += 1
        errors.append((line_no, line[start:i], "Invalid identifier"))
    elif dot_count > 1:
        errors.append((line_no, line[start:i], "Invalid numeric format"))
    elif dot_count == 1:
        add_token("FLOAT_CONST", line[start:i], line_no)
    else:
        add_token("INTEGER_CONST", line[start:i], line_no)

    return i


def scan_string(line, i, line_no):
    start = i  # i starts at the opening quote "
    i += 1

    while i < len(line):
        if line[i] == "\\":
            i += 2
        elif line[i] == '"':
            i += 1
            add_token("STRING_CONST", line[start:i], line_no)
            return i
        else:
            i += 1

    errors.append((line_no, line[start:], "Invalid string constant"))
    return i


def scan_character(line, i, line_no):
    start = i  # i starts at the opening quote '
    i += 1

    while i < len(line):
        if line[i] == "\\":
            i += 2
        elif line[i] == "'":
            i += 1
            add_token("CHARACTER_CONST", line[start:i], line_no)
            return i
        else:
            i += 1

    errors.append((line_no, line[start:], "Invalid character constant"))
    return i


def analyze(lines):
    in_block_comment = False

    for line_no in range(1, len(lines) + 1):  # loop through lines
        line = lines[line_no - 1]
        i = 0

        while i < len(line):  # loop through characters in line
            ch = line[i]

            if in_block_comment:
                if i + 1 < len(line) and line[i : i + 2] == "*/":
                    in_block_comment = False
                    i += 2
                else:
                    i += 1
                continue

            if ch.isspace():
                i += 1
            elif i + 1 < len(line) and line[i : i + 2] == "/*":
                in_block_comment = True
                i += 2
            elif ch.isalpha() or ch == "_":
                i = scan_identifier(line, i, line_no)
            elif ch.isdigit():
                i = scan_number(line, i, line_no)
            elif ch == '"':
                i = scan_string(line, i, line_no)
            elif ch == "'":
                i = scan_character(line, i, line_no)
            elif i + 3 <= len(line) and line[i : i + 3] in multi_ops:
                op = line[i : i + 3]
                add_token(multi_ops[op], op, line_no)
                i += 3
            elif i + 2 <= len(line) and line[i : i + 2] in multi_ops:
                op = line[i : i + 2]
                add_token(multi_ops[op], op, line_no)
                i += 2
            elif ch in single_ops:
                add_token(single_ops[ch], ch, line_no)
                i += 1
            elif ch in delimiters:
                add_token("DELIMITER", ch, line_no)
                i += 1
            else:
                errors.append((line_no, ch, "Unknown symbol"))
                i += 1


def print_output():
    print("Token Stream")
    for token_type, lexeme in tokens:
        print("<" + token_type + ", " + lexeme + ">")

    constants = (
        stats["Integer Constants"]
        + stats["Float Constants"]
        + stats["Character Constants"]
        + stats["String Constants"]
    )
    operators = (
        stats["Arithmetic Operators"]
        + stats["Relational Operators"]
        + stats["Logical Operators"]
        + stats["Bitwise Operators"]
        + stats["Assignment Operators"]
        + stats["Increment/Decrement Operators"]
    )

    print()
    print("Statistics")
    print("Total Tokens:", len(tokens))
    print("Keywords:", stats["Keywords"])
    print("Identifiers:", stats["Identifiers"])
    print("Constants:", constants)
    print("    Integer Constants:", stats["Integer Constants"])
    print("    Float Constants:", stats["Float Constants"])
    print("    Character Constants:", stats["Character Constants"])
    print("    String Constants:", stats["String Constants"])
    print("Operators:", operators)
    print("    Arithmetic Operators:", stats["Arithmetic Operators"])
    print("    Relational Operators:", stats["Relational Operators"])
    print("    Logical Operators:", stats["Logical Operators"])
    print("    Bitwise Operators:", stats["Bitwise Operators"])
    print("    Assignment Operators:", stats["Assignment Operators"])
    print("    Increment/Decrement Operators:", stats["Increment/Decrement Operators"])
    print("Delimiters:", stats["Delimiters"])

    print()
    print("Symbol Table")
    if len(symbol_table) == 0:
        print("No identifiers found")
    else:
        for name in symbol_table:
            count = symbol_table[name][0]
            first_line = symbol_table[name][1]
            print(
                name + " -> count: " + str(count) + ", first line: " + str(first_line)
            )

    print()
    print("Errors")
    if len(errors) == 0:
        print("No lexical errors found")
    else:
        for line_no, lexeme, message in errors:
            print("Line " + str(line_no) + ": " + message + " -> " + lexeme)


with open(input_file, "r") as file:
    lines = file.readlines()

analyze(lines)
print_output()
