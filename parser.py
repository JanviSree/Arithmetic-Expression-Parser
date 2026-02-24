import re

# 1. Tokenizer

token_specification = [
    ("NUMBER", r'\d+'),
    ("PLUS", r'\+'),
    ("MINUS", r'-'),
    ("MUL", r'\*'),
    ("DIV", r'/'),
    ("EQUAL", r'='),
    ("LPAREN", r'\('),
    ("RPAREN", r'\)'),
    ("SKIP", r'[ \t]+'),  # Skip spaces
]

token_regex = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in token_specification)

def tokenize(code):
    """Generator function to convert code string into tokens"""
    for mo in re.finditer(token_regex, code):
        kind = mo.lastgroup
        value = mo.group()
        if kind != "SKIP":
            yield (kind, value)
    yield ("EOF", "")  # End-of-file marker

# 2. Recursive Descent Parser

class Parser:
    def __init__(self, tokens):
        self.tokens = iter(tokens)
        self.current = next(self.tokens)
    
    def eat(self, token_type):
        if self.current[0] == token_type:
            self.current = next(self.tokens)
        else:
            raise SyntaxError(f"Expected {token_type} but got {self.current}")
    
    def parse(self):
        """Entry point for parsing equations or expressions"""
        left_value = self.expr()

        # If '=' appears, evaluate right-hand side and compare
        if self.current[0] == "EQUAL":
            self.eat("EQUAL")
            right_value = self.expr()
            if abs(left_value - right_value) < 1e-9:  # allow float comparison tolerance
                return f" Equation is TRUE ({left_value} = {right_value})"
            else:
                return f" Equation is FALSE ({left_value} ≠ {right_value})"
        
        # Otherwise, just return the arithmetic value
        if self.current[0] != "EOF":
            raise SyntaxError("Unexpected input after expression")
        return f" Expression Result = {left_value}"

    # Grammar rules
    def expr(self):
        result = self.term()
        while self.current[0] in ("PLUS", "MINUS"):
            op = self.current
            self.eat(op[0])
            right = self.term()
            if op[0] == "PLUS":
                result += right
            else:
                result -= right
        return result

    def term(self):
        result = self.factor()
        while self.current[0] in ("MUL", "DIV"):
            op = self.current
            self.eat(op[0])
            right = self.factor()
            if op[0] == "MUL":
                result *= right
            else:
                result /= right
        return result

    def factor(self):
        token = self.current
        if token[0] == "NUMBER":
            self.eat("NUMBER")
            return float(token[1])
        elif token[0] == "LPAREN":
            self.eat("LPAREN")
            result = self.expr()
            self.eat("RPAREN")
            return result
        else:
            raise SyntaxError(f"Unexpected token: {token}")

# 3. Run the Parser

if __name__ == "__main__":
    expr_input = input("Enter an arithmetic expression or equation: ")
    tokens = list(tokenize(expr_input))
    parser = Parser(tokens)
    try:
        result = parser.parse()
        print(result)
    except SyntaxError as e:
        print(f" Syntax Error: {e}")
