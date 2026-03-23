import streamlit as st

# 页面配置
st.set_page_config(
    page_title="中国增值税计算器",
    page_icon="🧮",
    layout="wide"
)

# 自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1e40af;
        text-align: center;
        margin-bottom: 2rem;
    }
    .taxpayer-card {
        padding: 1.5rem;
        border-radius: 0.5rem;
        border: 2px solid #e5e7eb;
        margin-bottom: 1rem;
        transition: all 0.3s;
    }
    .selected {
        border-color: #4f46e5;
        background-color: #eef2ff;
    }
    .result-box {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0fdf4;
        border: 1px solid #86efac;
        margin-top: 1rem;
    }
    .stNumberInput > div > div > input {
        font-size: 1.2rem;
    }
</style>
""", unsafe_allow_html=True)

# 初始化session state
if 'taxpayer_type' not in st.session_state:
    st.session_state.taxpayer_type = 'general'
if 'tax_rate' not in st.session_state:
    st.session_state.tax_rate = 0.13
if 'input_type' not in st.session_state:
    st.session_state.input_type = None
if 'sales_amount' not in st.session_state:
    st.session_state.sales_amount = 0.0
if 'tax_amount' not in st.session_state:
    st.session_state.tax_amount = 0.0
if 'total_amount' not in st.session_state:
    st.session_state.total_amount = 0.0

# 税率数据
general_tax_rates = {
    0.13: "13% - 销售货物、劳务、有形动产租赁服务、进口货物",
    0.09: "9% - 交通运输、邮政、基础电信、建筑、不动产租赁、销售不动产、土地使用权转让",
    0.06: "6% - 现代服务、增值电信服务、金融服务、生活服务",
    0.00: "0% - 出口货物等"
}

small_tax_rates = {
    0.03: "3% - 销售货物、提供加工修理修配劳务、销售服务、无形资产或不动产",
    0.05: "5% - 销售不动产（个人销售住房等特殊情况）",
    0.01: "1% - 小规模纳税人减按1%征收率（优惠政策期间）"
}

def calculate_vat(input_type, value, tax_rate):
    """计算增值税"""
    if value <= 0:
        return 0.0, 0.0, 0.0
    
    if input_type == 'sales':
        sales = value
        tax = sales * tax_rate
        total = sales + tax
    elif input_type == 'tax':
        if tax_rate == 0:
            return 0.0, 0.0, 0.0
        tax = value
        sales = tax / tax_rate
        total = sales + tax
    elif input_type == 'total':
        total = value
        sales = total / (1 + tax_rate)
        tax = total - sales
    else:
        return 0.0, 0.0, 0.0
    
    return sales, tax, total

def format_currency(amount):
    """格式化货币显示"""
    return f"¥ {amount:,.2f}"

# 页面标题
st.markdown('<div class="main-header">🧮 中国增值税计算器</div>', unsafe_allow_html=True)

# 信息提示框
with st.expander("📖 使用说明", expanded=False):
    st.markdown("""
    **使用步骤：**
    - 首先选择纳税人类型（一般纳税人或小规模纳税人）
    - 选择适用的税率或征收率
    - 在销售额、税额或税价合计中任意一栏输入数值
    - 系统将自动计算其他两栏的数值
    - 所有金额保留两位小数
    
    **纳税人类型区别：**
    - **一般纳税人：** 年应税销售额超过500万元，适用税率13%、9%、6%等，可抵扣进项税额
    - **小规模纳税人：** 年应税销售额不超过500万元，适用征收率3%、5%、1%等，不得抵扣进项税额
    """)

st.markdown("---")

# 纳税人类型选择
st.subheader("📋 第一步：选择纳税人类型")

col1, col2 = st.columns(2)

with col1:
    if st.button("🏢 一般纳税人\n可抵扣进项税额", use_container_width=True, 
                 type="primary" if st.session_state.taxpayer_type == 'general' else "secondary"):
        st.session_state.taxpayer_type = 'general'
        st.session_state.tax_rate = 0.13
        st.session_state.sales_amount = 0.0
        st.session_state.tax_amount = 0.0
        st.session_state.total_amount = 0.0
        st.rerun()

with col2:
    if st.button("🏪 小规模纳税人\n简易计税方法", use_container_width=True,
                 type="primary" if st.session_state.taxpayer_type == 'small' else "secondary"):
        st.session_state.taxpayer_type = 'small'
        st.session_state.tax_rate = 0.03
        st.session_state.sales_amount = 0.0
        st.session_state.tax_amount = 0.0
        st.session_state.total_amount = 0.0
        st.rerun()

st.markdown("---")

# 税率选择
current_rates = general_tax_rates if st.session_state.taxpayer_type == 'general' else small_tax_rates
rate_label = "税率" if st.session_state.taxpayer_type == 'general' else "征收率"

st.subheader(f"💰 第二步：选择{rate_label}")

rate_options = [f"{rate*100:.0f}% - {desc.split(' - ')[1]}" for rate, desc in current_rates.items()]
rate_values = list(current_rates.keys())

selected_rate_index = rate_values.index(st.session_state.tax_rate) if st.session_state.tax_rate in rate_values else 0
selected_rate = st.selectbox(
    f"请选择适用的{rate_label}",
    options=rate_options,
    index=selected_rate_index,
    label_visibility="collapsed"
)

st.session_state.tax_rate = rate_values[rate_options.index(selected_rate)]

st.markdown("---")

# 计算输入区域
st.subheader("🔢 第三步：输入金额（任选一项）")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**销售额（不含税）**")
    sales_input = st.number_input(
        "销售额",
        min_value=0.0,
        value=0.0,
        step=100.0,
        format="%.2f",
        key="sales_input",
        label_visibility="collapsed"
    )
    if sales_input > 0 and sales_input != st.session_state.sales_amount:
        st.session_state.input_type = 'sales'
        sales, tax, total = calculate_vat('sales', sales_input, st.session_state.tax_rate)
        st.session_state.sales_amount = sales
        st.session_state.tax_amount = tax
        st.session_state.total_amount = total

with col2:
    st.markdown("**税额**")
    tax_input = st.number_input(
        "税额",
        min_value=0.0,
        value=0.0,
        step=10.0,
        format="%.2f",
        key="tax_input",
        label_visibility="collapsed"
    )
    if tax_input > 0 and tax_input != st.session_state.tax_amount:
        st.session_state.input_type = 'tax'
        sales, tax, total = calculate_vat('tax', tax_input, st.session_state.tax_rate)
        st.session_state.sales_amount = sales
        st.session_state.tax_amount = tax
        st.session_state.total_amount = total

with col3:
    st.markdown("**税价合计（含税）**")
    total_input = st.number_input(
        "税价合计",
        min_value=0.0,
        value=0.0,
        step=100.0,
        format="%.2f",
        key="total_input",
        label_visibility="collapsed"
    )
    if total_input > 0 and total_input != st.session_state.total_amount:
        st.session_state.input_type = 'total'
        sales, tax, total = calculate_vat('total', total_input, st.session_state.tax_rate)
        st.session_state.sales_amount = sales
        st.session_state.tax_amount = tax
        st.session_state.total_amount = total

# 显示当前税率
st.markdown("---")
taxpayer_label = "一般纳税人" if st.session_state.taxpayer_type == 'general' else "小规模纳税人"
st.info(f"📊 当前设置：{taxpayer_label} | {rate_label}：{st.session_state.tax_rate*100:.0f}%")

# 显示计算结果
if st.session_state.input_type is not None and (st.session_state.sales_amount > 0 or st.session_state.tax_amount > 0 or st.session_state.total_amount > 0):
    st.markdown("---")
    st.subheader("✅ 计算结果")
    
    result_col1, result_col2, result_col3 = st.columns(3)
    
    with result_col1:
        st.metric("销售额（不含税）", format_currency(st.session_state.sales_amount))
    
    with result_col2:
        st.metric("税额", format_currency(st.session_state.tax_amount))
    
    with result_col3:
        st.metric("税价合计（含税）", format_currency(st.session_state.total_amount))
    
    # 计算公式说明
    st.markdown("---")
    st.subheader("📐 计算公式")
    st.markdown(f"""
    <div class="result-box">
    <strong>{taxpayer_label}计算公式：</strong><br>
    • 销售额 = 税价合计 ÷ (1 + {rate_label})<br>
    • 税额 = 销售额 × {rate_label}<br>
    • 税价合计 = 销售额 + 税额<br><br>
    <strong>本次计算：</strong><br>
    • 销售额 = {format_currency(st.session_state.sales_amount)}<br>
    • 税额 = {format_currency(st.session_state.sales_amount)} × {st.session_state.tax_rate*100:.0f}% = {format_currency(st.session_state.tax_amount)}<br>
    • 税价合计 = {format_currency(st.session_state.sales_amount)} + {format_currency(st.session_state.tax_amount)} = {format_currency(st.session_state.total_amount)}
    </div>
    """, unsafe_allow_html=True)

# 重置按钮
st.markdown("---")
if st.button("🔄 清空重置", use_container_width=True, type="secondary"):
    st.session_state.sales_amount = 0.0
    st.session_state.tax_amount = 0.0
    st.session_state.total_amount = 0.0
    st.session_state.input_type = None
    st.rerun()

# 页脚
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #6b7280; font-size: 0.9rem; padding: 2rem 0;'>
    <p>⚠️ 本工具仅供参考，实际纳税请以税务机关规定为准</p>
    <p>中国增值税计算器 | Python + Streamlit</p>
</div>
""", unsafe_allow_html=True)