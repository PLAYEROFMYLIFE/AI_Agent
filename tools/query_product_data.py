

# -*- coding: utf-8 -*-
# 文件编码声明

import sqlite3  # 导入 SQLite 数据库操作模块


def query_by_product_name(product_name):
    """
    根据产品名称（支持模糊匹配）查询商品数据库。

    参数:
        product_name (str): 要搜索的产品名称关键词

    返回:
        list: 匹配到的产品记录列表，每条记录为一个元组
    """
    # 连接到本地 SQLite 数据库文件 'SportsEquipment.db'
    # conn = sqlite3.connect('SportsEquipment.db')
    # cursor = conn.cursor() #创建游标对象

    # # 执行 SQL 查询：使用 LIKE 进行模糊匹配（% 表示任意字符）
    # cursor.execute("SELECT * FROM products WHERE product_name LIKE ?", ('%' + product_name + '%',))

    # # 获取所有匹配结果
    # rows = cursor.fetchall()

    # # 关闭数据库连接，释放资源
    # conn.close()
    
    with sqlite3.connect('SportsEquipment.db') as conn:  # 使用 with 语句确保连接正确关闭
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE product_name LIKE ?", ('%' + product_name + '%',))
        rows = cursor.fetchall()

    return rows


def create_and_populate_database():
    """
    创建商品数据库表（如果不存在），并插入初始商品数据。
    同时验证数据是否成功写入。

    返回:
        list: 数据库中所有商品记录（用于调试或验证）
    """
    # 连接数据库（若文件不存在则自动创建）
    conn = sqlite3.connect('SportsEquipment.db')
    cursor = conn.cursor()

    # 检查 'products' 表是否存在
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products';")
    if cursor.fetchone() is None:
        # 表不存在，创建新表
        cursor.execute('''
        CREATE TABLE products (
            product_id TEXT,          -- 商品编号
            product_name TEXT,        -- 商品名称
            description TEXT,         -- 商品描述
            specifications TEXT,      -- 规格参数
            usage TEXT,               -- 适用场景
            brand TEXT,               -- 品牌
            price REAL,               -- 价格（浮点数）
            stock_quantity INTEGER    -- 库存数量
        )
        ''')

        # 定义初始商品数据列表（10 条示例数据）
        products = [
            ('001', '足球', '高品质职业比赛用球，符合国际标准', '圆形，直径22 cm', '职业比赛、学校体育课', '耐克', 120,
             50),
            ('002', '羽毛球拍', '轻量级，适合初中级选手，提供优秀的击球感受', '碳纤维材质，重量85 g', '业余比赛、家庭娱乐',
             '尤尼克斯', 300, 30),
            ('003', '篮球', '室内外可用，耐磨耐用，适合各种天气条件', '皮质，标准7号球', '学校、社区运动场', '斯伯丁', 200,
             40),
            ('004', '跑步鞋', '适合长距离跑步，舒适透气，提供良好的足弓支撑', '多种尺码，透气网布', '长跑、日常训练',
             '阿迪达斯', 500, 20),
            ('005', '瑜伽垫', '防滑材料，厚度适中，易于携带和清洗', '长180cm，宽60cm，厚5mm', '瑜伽、普拉提', '曼达卡', 150,
             25),
            ('006', '速干运动衫', '吸汗快干，适合各种户外运动，持久舒适', 'S/M/L/XL，多色可选', '运动、徒步、旅游', '诺斯脸',
             180, 60),
            ('007', '电子计步器', '精确计步，带心率监测功能，蓝牙连接手机应用', '可充电，续航7天', '日常健康管理、运动',
             'Fitbit', 250, 15),
            ('008', '乒乓球拍套装', '包括两只拍子和三个球，适合家庭娱乐和业余训练', '标准尺寸，拍面防滑处理', '家庭、社区',
             '双鱼', 160, 35),
            ('009', '健身手套', '抗滑耐磨，保护手部，适合各种健身活动', '多种尺码，通风设计', '健身房、户外运动',
             'Under Armour', 120, 50),
            ('010', '膝盖护具', '减少运动伤害，提供良好的支撑和保护，适合篮球和足球运动', '弹性织物，可调节紧度',
             '篮球、足球及其他运动', '麦克戴维', 220, 40)
        ]

        # 批量插入商品数据
        cursor.executemany('''
        INSERT INTO products (product_id, product_name, description, specifications, usage, brand, price, stock_quantity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', products)

        # 提交事务，确保数据写入磁盘
        conn.commit()

    # 查询所有商品用于验证（可选）
    cursor.execute('SELECT * FROM products')
    all_rows = cursor.fetchall()

    # 关闭数据库连接
    conn.close()

    return all_rows


if __name__ == '__main__':
    # 当直接运行此脚本时，初始化数据库并插入示例数据
    create_and_populate_database()