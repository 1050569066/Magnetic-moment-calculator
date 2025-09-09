import math
import tkinter as tk
from tkinter import ttk, messagebox


class SpectroscopyCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("磁矩计算通")
        self.root.geometry("500x450")  # 增加高度以容纳新选项

        # 初始化变量
        self.layer_var = tk.StringVar(value="d")
        self.ligand_effect_var = tk.BooleanVar(value=False)
        self.electron_count_var = tk.StringVar(value="0")

        # 创建界面
        self.create_widgets()

        # 初始更新界面
        self.update_interface()

    def create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 电子层选择
        ttk.Label(main_frame, text="选择电子层:").grid(row=0, column=0, sticky=tk.W, pady=5)
        layer_frame = ttk.Frame(main_frame)
        layer_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=5)

        ttk.Radiobutton(layer_frame, text="d轨道", variable=self.layer_var,
                        value="d", command=self.update_interface).pack(side=tk.LEFT)
        ttk.Radiobutton(layer_frame, text="f轨道", variable=self.layer_var,
                        value="f", command=self.update_interface).pack(side=tk.LEFT)
        ttk.Radiobutton(layer_frame, text="d、s1组合", variable=self.layer_var,
                        value="ds1", command=self.update_interface).pack(side=tk.LEFT)

        # 轨道角动量猝灭选项
        self.ligand_frame = ttk.Frame(main_frame)
        self.ligand_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)

        ttk.Checkbutton(self.ligand_frame, text="考虑轨道角动量猝灭",
                        variable=self.ligand_effect_var).pack(side=tk.LEFT)

        # 电子数量输入
        self.electron_label = ttk.Label(main_frame, text="输入d层电子数量:")
        self.electron_label.grid(row=2, column=0, sticky=tk.W, pady=5)
        self.electron_entry = ttk.Entry(main_frame, textvariable=self.electron_count_var)
        self.electron_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=5)

        # 计算按钮
        ttk.Button(main_frame, text="计算", command=self.calculate).grid(row=3, column=0, columnspan=2, pady=10)

        # 结果显示区域
        ttk.Label(main_frame, text="计算结果:").grid(row=4, column=0, sticky=tk.W, pady=5)

        result_frame = ttk.Frame(main_frame, relief=tk.SUNKEN, padding="5")
        result_frame.grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)

        # 创建文本部件显示结果
        self.result_text = tk.Text(result_frame, height=10, width=60)
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)

        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        # 添加关于按钮
        about_button = ttk.Button(main_frame, text="关于", command=self.show_about)
        about_button.grid(row=6, column=0, columnspan=2, pady=10)

        # 配置网格权重
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(5, weight=1)
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

    def show_about(self):
        about_text = """
磁矩计算通 by 大臣的二红

版本: 2.0
开发日期: 2025.9.9

本程序用于计算过渡金属离子的光谱项和磁性质。
功能包括:
- d轨道和f轨道电子配置计算
- 考虑或不考虑轨道角动量猝灭效应
- 计算轨道角动量量子数(L)、自旋量子数(S)、总角动量量子数(J)
- 计算朗德g因子和有效磁矩

使用说明:
1. 选择电子层类型(d或f)
2. 对于d轨道，可选择是否考虑轨道角动量猝灭
3. 输入电子数量(0-10 for d, 0-14 for f)
4. 点击"计算"按钮查看结果
5. 本程序暂无法计算如铬原子(3d5 4s1)这样的两层均有磁矩贡献的原子或离子
6. 若磁矩来自s或p层，太简单了，自己算

注意: 本程序基于洪特规则和量子力学原理进行计算。

Version 2.0 更新日志2025.9.9
-添加对诸如Cr电子层磁矩贡献不唯一的原子的支持
"""

        messagebox.showinfo("关于", about_text)

    def update_interface(self):
        # 根据选择的电子层更新界面
        layer = self.layer_var.get()

        if layer == "f":
            # f轨道时隐藏轨道角动量猝灭选项
            self.ligand_frame.grid_remove()
            self.electron_label.config(text="输入f层电子数量:")
        elif layer == "ds1":
            # d、s1组合时显示轨道角动量猝灭选项
            self.ligand_frame.grid()
            self.electron_label.config(text="输入d层电子数量:")
        else:  # d轨道
            # d轨道时显示轨道角动量猝灭选项
            self.ligand_frame.grid()
            self.electron_label.config(text="输入d层电子数量:")

    def validate_electron_count(self, count_str, max_count):
        try:
            count = int(count_str)
            if 0 <= count <= max_count:
                return count
            else:
                return 0
        except ValueError:
            return 0

    def calculate(self):
        # 获取输入值
        layer = self.layer_var.get()
        consider_ligand = self.ligand_effect_var.get()
        electron_count_str = self.electron_count_var.get()

        # 验证电子数量
        if layer == "d" or layer == "ds1":
            max_electrons = 10
        else:
            max_electrons = 14

        electron_count = self.validate_electron_count(electron_count_str, max_electrons)

        if electron_count == 0 and electron_count_str != "0":
            messagebox.showwarning("输入警告", f"电子数量必须在0到{max_electrons}之间，且为整数。已自动设置为0。")
            self.electron_count_var.set("0")

        # 执行计算
        result = self.perform_calculation(layer, consider_ligand, electron_count)

        # 显示结果
        self.display_result(result)

    def perform_calculation(self, layer, consider_ligand, electron_count):
        L = S = J = g = n = 0
        s_electrons = 0

        if layer == "d":
            l_list = [2, 1, 0, -1, -2]

            if consider_ligand:
                # 考虑轨道角动量猝灭
                if electron_count < 5:
                    S = 0.5 * electron_count
                else:
                    S = 0.5 * (10 - electron_count)
                n = 2 * S
                result = f"d轨道电子，考虑轨道角动量猝灭\n电子数量: {electron_count}\n轨道角动量量子数 L=0 (轨道角动量淬灭)\n自旋量子数 S={S}\n总角动量量子数 J=未计算\ng因子 g=未计算\n有效磁矩 n={n}"
            else:
                # 不考虑轨道角动量猝灭
                if electron_count < 5:
                    for i in range(electron_count):
                        L += l_list[i]
                    S = 0.5 * electron_count
                    J = abs(S - L)
                else:
                    for i in range(electron_count - 5):
                        L += l_list[i]
                    S = 0.5 * (10 - electron_count)
                    J = abs(S + L)

                try:
                    g = 1 + (J * (J + 1) + S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1)) if J != 0 else 0
                except ZeroDivisionError:
                    g = 0

                n = (math.sqrt(J * (J + 1))) * g
                result = f"d轨道电子，不考虑轨道角动量猝灭\n电子数量: {electron_count}\n轨道角动量量子数 L={L}\n自旋量子数 S={S}\n总角动量量子数 J={J}\ng因子 g={g}\n有效磁矩 n={n}"

        elif layer == "ds1":
            # d、s1组合计算
            l_list = [2, 1, 0, -1, -2]
            s_electrons = 1  # s层固定为1个电子

            if consider_ligand:
                # 考虑轨道角动量猝灭
                if electron_count < 5:
                    S_d = 0.5 * electron_count
                else:
                    S_d = 0.5 * (10 - electron_count)
                # s电子自旋与d电子平行
                S = S_d + 0.5
                n = 2 * S
                result = f"d、s1组合，考虑轨道角动量猝灭\nd层电子数量: {electron_count}, s层电子数量: 1\n轨道角动量量子数 L=0 (轨道角动量淬灭)\n自旋量子数 S={S}\n总角动量量子数 J=未计算\ng因子 g=未计算\n有效磁矩 n={n}"
            else:
                # 不考虑轨道角动量猝灭
                # 计算d层的L和S
                if electron_count < 5:
                    for i in range(electron_count):
                        L += l_list[i]
                    S_d = 0.5 * electron_count
                else:
                    for i in range(electron_count - 5):
                        L += l_list[i]
                    S_d = 0.5 * (10 - electron_count)

                # s电子自旋与d电子平行
                S = S_d + 0.5

                # 判断总电子数是否达到半满
                total_electrons = electron_count + s_electrons
                if total_electrons < 5.5:  # 半满为5.5 (d层10个+s层2个的一半)
                    J = abs(S - L)
                else:
                    J = S + L

                try:
                    g = 1 + (J * (J + 1) + S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1)) if J != 0 else 0
                except ZeroDivisionError:
                    g = 0

                n = (math.sqrt(J * (J + 1))) * g
                result = f"d、s1组合，不考虑轨道角动量猝灭\nd层电子数量: {electron_count}, s层电子数量: 1\n轨道角动量量子数 L={L}\n自旋量子数 S={S}\n总角动量量子数 J={J}\ng因子 g={g}\n有效磁矩 n={n}"

        else:  # f轨道
            l_list2 = [3, 2, 1, 0, -1, -2, -3]

            if electron_count < 7:
                for i in range(electron_count):
                    L += l_list2[i]
                S = 0.5 * electron_count
                J = abs(S - L)
            else:
                for i in range(electron_count - 7):
                    L += l_list2[i]
                S = 0.5 * (14 - electron_count)
                J = abs(S + L)

            try:
                g = 1 + (J * (J + 1) + S * (S + 1) - L * (L + 1)) / (2 * J * (J + 1)) if J != 0 else 0
            except ZeroDivisionError:
                g = 0

            n = (math.sqrt(J * (J + 1))) * g
            result = f"f轨道电子\n电子数量: {electron_count}\n轨道角动量量子数 L={L}\n自旋量子数 S={S}\n总角动量量子数 J={J}\ng因子 g={g}\n有效磁矩 n={n}"

        return result

    def display_result(self, result):
        # 清空当前文本并插入新结果
        self.result_text.delete(1.0, tk.END)
        self.result_text.insert(tk.END, result + "\n\n")

        # 添加分隔线
        self.result_text.insert(tk.END, "-" * 50 + "\n")
        self.result_text.insert(tk.END, "此程序由大臣的二红编写")

        # 滚动到最底部
        self.result_text.see(tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = SpectroscopyCalculator(root)
    root.mainloop()