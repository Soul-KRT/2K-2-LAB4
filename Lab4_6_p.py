import numpy as np  
def main():
    # 1) Умножение матриц A (3x5) и B (5x2)
    A = np.random.randint(1, 10, size=(3, 5))
    B = np.random.randint(1, 10, size=(5, 2))
    C = A @ B  

    print("1) A (3x5) =\n", A)
    print("   B (5x2) =\n", B)
    print("   C = A @ B (3x2) =\n", C)

    # 2) Умножение матрицы (5x3) на трёхмерный вектор
    M = np.random.randint(1, 10, size=(5, 3))
    v = np.random.randint(1, 10, size=(3,))
    res_vec = M @ v 

    print("\n2) M (5x3) =\n", M)
    print("   v (3,)  =\n", v)
    print("   M @ v   =\n", res_vec)

    # 3) Решение произвольной системы линейных уравнений A_sys * x = b
    A_sys = np.array([[3, 2, -1],
                      [2, -2, 4],
                      [-1, 0.5, -1]], dtype=float)
    b_sys = np.array([1, -2, 0], dtype=float)
    x = np.linalg.solve(A_sys, b_sys)  

    print("\n3) Система A_sys x = b:")
    print("A_sys =\n", A_sys)
    print("b_sys =\n", b_sys)
    print("Решение x =\n", x)
    print("Проверка A_sys @ x =\n", A_sys @ x)

    # 4) Определитель матрицы
    M_det = np.random.randint(1, 10, size=(3, 3))
    det_M = np.linalg.det(M_det) 

    print("\n4) Матрица для детерминанта M_det =\n", M_det)
    print("det(M_det) =", det_M)

    # 5) Обратная и транспонированная матрицы
    if abs(det_M) > 1e-8:  # матрица обратима
        M_inv = np.linalg.inv(M_det)
        print("\n5) Обратная матрица M_det^{-1} =\n", M_inv)
        print("Проверка M_det @ M_inv ≈ I =\n", M_det @ M_inv)
    else:
        print("\n5) Матрица M_det вырождена, обратной нет.")

    M_T = M_det.T
    print("Транспонированная матрица M_det^T =\n", M_T)

    # 6) Демонстрация: det = произведение собственных значений (на примере 5x5)
    M5 = np.random.randint(1, 10, size=(5, 5))
    det_M5 = np.linalg.det(M5)
    eigvals, _ = np.linalg.eig(M5) 
    prod_eig = np.prod(eigvals)     

    print("\n6) Матрица 5x5 M5 =\n", M5)
    print("det(M5) =", det_M5)
    print("Собственные значения M5 =\n", eigvals)
    print("Произведение собственных значений =", prod_eig)
    print("Разница det(M5) - prod(eigvals) =", det_M5 - prod_eig)


if __name__ == "__main__":
    main()

