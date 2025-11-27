def fib(n):
    """Return the fibonacci number at specified position."""
    a = 0
    b = 1
    c = 1
    while c < n:
        tmp = b
        b += a
        a = tmp
        c += 1
    return a

if __name__ == "__main__":
    print(fib(8))
        
