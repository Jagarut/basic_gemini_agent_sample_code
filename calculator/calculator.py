def calculate(expression):
  return eval(expression)

if __name__ == '__main__':
  expression = input("Enter an expression: ")
  result = calculate(expression)
  print(result)