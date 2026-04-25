def decorator(func):
    def wrapper():
        print('функция началось')
        func()
        print('функция закончилась')
    return wrapper
# def hello():
#     print('привет')

# hello = decorator(hello)
@decorator 
def hello():
    print('привет')

hello()
def check(text):
    def real_decorator(func):
        def wrapper():
            print(text)
            print('проверка доступ')
            func()
        return wrapper
    return real_decorator
@check('примерный текст')
def profile():
    print('личный кабинет')

profile()