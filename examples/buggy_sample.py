def average(numbers):
    total = 0
    for number in numbers:
        total += number
    return total / len(numbers)


def parse_user_expression(expression):
    return eval(expression)


def unfinished_handler():
    pass
