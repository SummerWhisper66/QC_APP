def ratio_conversion(A, B, X):
    """
    计算基于比例A:B和给定值X的对应值Y。

    参数:
    - A: 比例的第一个数值
    - B: 比例的第二个数值
    - X: 已知的目标值

    返回:
    - Y: 与X对应的换算结果
    """
    if A == 0:
        raise ValueError("A不能为零，除数不能为零。")
    if B == 0:
        raise ValueError("B不能为零，比例无意义。")
    return (B * X) / A


def get_user_input():
    """
    获取用户的输入，选择比例并输入目标值X。

    返回:
    - ratio: 选择的比例(A, B)
    - X: 目标值
    """
    # 扩展比例选项，支持小数比例
    ratios = {
        "1": (16, 9),
        "2": (4, 3),
        "3": (2, 1),
        "4": (21, 9),
        "5": (1.618, 1),  # 黄金比例
    }

    while True:
        try:
            print("\n请选择比例：")
            print("1. 16:9")
            print("2. 4:3")
            print("3. 2:1")
            print("4. 21:9")
            print("5. 黄金比例 (1.618:1)")
            print("6. 自定义比例 (A:B)")
            print("7. 退出程序")
            choice = input("请输入选择的比例编号 (1/2/3/4/5/6/7): ").strip()

            if choice == "7":
                print("程序已退出。")
                exit(0)
            elif choice in ratios:
                return ratios[choice]
            elif choice == "6":
                A = float(input("请输入比例的A值: "))
                B = float(input("请输入比例的B值: "))
                if A <= 0 or B <= 0:
                    raise ValueError("比例的值必须为正数。")
                return A, B
            else:
                print("无效的选择，请重新选择！")

        except ValueError as e:
            print(f"输入无效：{e}，请重新输入。")


def main():
    """
    主函数，控制程序逻辑。
    """
    print("欢迎使用比例换算程序！")
    while True:
        # 获取用户选择的比例
        ratio = get_user_input()
        A, B = ratio

        while True:
            try:
                # 输入目标值X
                X = float(input(f"\n您选择的比例是 {A}:{B}。请输入目标值X: "))
                if X <= 0:
                    raise ValueError("目标值X必须为正数。")

                # 计算对应的Y值
                Y = ratio_conversion(A, B, X)

                # 输出结果
                print(f"目标值X为 {X}，对应的Y值为 {Y:.2f}")

                # 提供后续操作选项
                print("\n请选择下一步操作：")
                print("1. 使用当前比例继续计算")
                print("2. 返回上级重新选择比例")
                print("3. 退出程序")
                next_action = input("请输入操作编号 (1/2/3): ").strip()

                if next_action == "2":
                    break  # 返回上级重新选择比例
                elif next_action == "3":
                    print("程序已退出。")
                    exit(0)
                elif next_action == "1" or next_action == "":
                    # 默认继续用当前比例计算
                    continue
                else:
                    print("无效的选择，请重新输入。")
            except ValueError as e:
                print(f"输入无效：{e}，请重新输入。")


if __name__ == "__main__":
    main()
