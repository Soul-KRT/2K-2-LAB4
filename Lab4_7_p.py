import sympy as sp
import matplotlib.pyplot as plt  # для графиков
import numpy as np 
def main():
    # Функция, производная и интеграл 
    x = sp.symbols('x')
    f = x**3 * sp.sin(x)  

    f_prime = sp.diff(f, x)          
    F = sp.integrate(f, x)          

    print("Функция f(x) =", f)
    print("Производная f'(x) =", f_prime)
    print("Интеграл F(x) =", F)

    # Графики f, f', F на отрезке [-2π, 2π]
    f_lambda = sp.lambdify(x, f, 'numpy')
    f_prime_lambda = sp.lambdify(x, f_prime, 'numpy')
    F_lambda = sp.lambdify(x, F, 'numpy')

    xs = np.linspace(-2*np.pi, 2*np.pi, 400)
    ys_f = f_lambda(xs)
    ys_fp = f_prime_lambda(xs)
    ys_F = F_lambda(xs)

    plt.figure(figsize=(10, 6))
    plt.plot(xs, ys_f, label="f(x) = x^3 sin(x)")
    plt.plot(xs, ys_fp, label="f'(x)")
    plt.plot(xs, ys_F, label="F(x) = ∫f(x)dx")
    plt.axhline(0, color="black", linewidth=0.5)
    plt.legend()
    plt.grid(True)
    plt.title("f, f' и интеграл F(x)")
    plt.show()

    #  3. Решение нелинейного уравнения 
    # Пример: sin(x) = x/2
    eq = sp.Eq(sp.sin(x), x/2)
    root1 = sp.nsolve(sp.sin(x) - x/2, 1)
    root0 = sp.nsolve(sp.sin(x) - x/2, 0)

    print("\nНелинейное уравнение sin(x) = x/2")
    print("Корень около 0:", float(root0))
    print("Корень около 1:", float(root1))

    #  Решение системы нелинейных уравнений 
    y = sp.symbols('y')
    eq1 = sp.Eq(x**2 + y**2, 5)
    eq2 = sp.Eq(x*y, 1)
    sol_sys = sp.solve((eq1, eq2), (x, y), dict=True)

    print("\nСистема нелинейных уравнений:")
    print("x^2 + y^2 = 5")
    print("x*y = 1")
    print("Решения:")
    for sol in sol_sys:
        print("x =", sol[x], ", y =", sol[y])
    x0, y0 = 2, 0.5
    sol_num = sp.nsolve((eq1, eq2), (x, y), (x0, y0))
    print("Численное решение около (2, 0.5): x =", float(sol_num[0]), ", y =", float(sol_num[1]))


if __name__ == "__main__":
    main()

