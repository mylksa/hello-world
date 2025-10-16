def fibonacci(n):
    Fibo = [1, 1]
    while len(Fibo) < n:
        Fibo.append(Fibo[-1] + Fibo[-2])
    return Fibo

my_list = fibonacci(5)
print(my_list)