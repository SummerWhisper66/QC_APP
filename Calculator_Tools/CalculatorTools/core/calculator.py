from CalculatorTools.utils.logger import get_logger

class Calculator:
    def __init__(self):
        self.current_number = ''
        self.first_number = None
        self.operation = None
        self.new_number = True
        self.logger = get_logger()
        self.logger.info("计算器核心模块初始化完成")
        
    def input_number(self, number):
        if self.new_number:
            self.current_number = number
            self.new_number = False
        else:
            self.current_number += number
        self.logger.debug(f"输入数字: {number}, 当前数字: {self.current_number}")
        return self.current_number
    
    def input_decimal(self):
        if '.' not in self.current_number:
            self.current_number += '.'
        return self.current_number
    
    def set_operation(self, operation):
        if self.current_number == '':
            self.current_number = '0'
        if self.first_number is None:
            self.first_number = float(self.current_number)
        else:
            self.calculate()
        self.operation = operation
        self.new_number = True
        self.logger.info(f"设置运算符: {operation}, 第一个数字: {self.first_number}")
        
    def calculate(self):
        if self.first_number is not None and self.operation is not None:
            second_number = float(self.current_number)
            self.logger.info(f"执行计算: {self.first_number} {self.operation} {second_number}")
            
            if self.operation == '+':
                result = self.first_number + second_number
            elif self.operation == '-':
                result = self.first_number - second_number
            elif self.operation == '×':
                result = self.first_number * second_number
            elif self.operation == '÷':
                if second_number == 0:
                    self.logger.error("除数为零错误")
                    return "错误：除数不能为零"
                result = self.first_number / second_number
                
            self.first_number = result
            self.current_number = str(result)
            self.operation = None
            self.new_number = True
            self.logger.info(f"计算结果: {result}")
            return self.current_number
        return self.current_number
    
    def clear(self):
        self.current_number = ''
        self.first_number = None
        self.operation = None
        self.new_number = True
        self.logger.info("清除计算器状态")
        return '0'
    
    def calculate_ratio(self, value1, value2):
        try:
            value1 = float(value1)
            value2 = float(value2)
            if value2 == 0:
                return "错误：除数不能为零"
            return str(value1 / value2)
        except ValueError:
            return "错误：请输入有效的数字" 