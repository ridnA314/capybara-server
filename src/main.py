def add(a : int, b : int) -> int:
    return a + b

def if_example(number : int, threshold : int) -> bool:
    if number >= threshold:
        return True
    else:
        return False

def main():
    result = add(1, 2)
    print(result)
    print(if_example(result, 3))

if __name__ == '__main__':
    main()