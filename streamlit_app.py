"""Публичная учебная модель, без загрузки клиентских файлов."""
import streamlit as st
from stockout import SALES, compare

st.set_page_config(page_title="Риск дефицита · Drandidis-AI", page_icon="📦", layout="centered")
st.html("""
<style>
[data-testid="stMainBlockContainer"] {max-width: 954px; padding-top:3.3rem; padding-bottom:3rem}
.kicker,.eyebrow {font-size:.76rem; font-weight:700; letter-spacing:.11em; text-transform:uppercase}
.kicker {color:#528bcd}
.week {display:grid;grid-template-columns:repeat(7,1fr); gap:7px; margin:12px 0 8px}
.cell {padding:10px 2px; background:rgba(63,135,205,.105); border-radius:10px;text-align:center}
.cell.off {background:repeating-linear-gradient(-45deg,rgba(135,143,153,.12) 0 3px,transparent 3px 6px)}
.cell small {font-size:.75rem; opacity:.8}
.cell b {font-size:1.19rem; display:block; font-variant-numeric:tabular-nums}
.pair {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:2px}
.panel {border-radius:17px;padding:20px 22px;background:#eaf1f9;color:#142b44}
.panel.dark {background:#10233c;color:#f7fbff}
.panel .qty {font-size:clamp(1.38rem,3.4vw,2rem);font-weight:720;letter-spacing:-.04em;margin:9px 0 7px}
.panel.dark .qty {color:#ffac82}
.track {height:8px;border-radius:6px;margin:15px 0;background:#c6d7e9;position:relative}
.dark .track {background:#354962}
.track span {height:100%;border-radius:6px;background:#3a78bd;display:block}
.dark .track span {background:#ff9366}
.track i {position:absolute;top:-4px;width:2px;height:16px;background:currentColor}
@media(max-width:570px){.pair{grid-template-columns:1fr}.panel{padding:15px}.week{gap:4px}}
</style>
<div class="kicker">Drandidis-AI　 /　 Склад　 ·　 Учебный пример</div>
""")
st.title("Хватит ли товара до поставки?")
st.write("За неделю магазин продал 48 комплектов крепежа. В пятницу полка уже была пуста. "
         "Как изменится план, если три дня без товара принять за три дня без спроса?")
mode = st.radio("Что происходило с пятницы по воскресенье?",
                ["Товара не было", "Товар был, продаж не было"], horizontal=True, label_visibility="collapsed")
week = SALES if mode == "Товара не было" else tuple(x or 0 for x in SALES)
cells = "".join(f'<div class="cell {"off" if x is None else ""}"><small>{day}</small>'
                f'<b>{x if x is not None else "—"}</b></div>'
                for day, x in zip("ПН ВТ СР ЧТ ПТ СБ ВС".split(), week))
st.html(f'<div class="week">{cells}</div>')
st.caption("Продажи за день, шт. Прочерк означает пустую полку. Ноль при наличии товара входит в среднее.")
left, right = st.columns(2)
stock = left.slider("Свободный остаток, шт.", 0, 150, 54, help="Уже за вычетом брони. По умолчанию 60 минус 6.")
delay = right.slider("Задержка поставки, дней", 0, 5, 0)
days = 6 + delay
a, b = compare(stock, 0, 6, delay, week)
maximum = max(a.need,b.need,stock)
st.subheader(f"До приёмки пройдёт {days} дн.")

def panel(item, title, css):
    headline = (f"Не хватит {item.shortage} шт." if item.shortage else
                (f"Останется {item.balance} шт." if item.balance else "Хватит впритык"))
    rate = f"{float(item.daily):.2f}".rstrip("0").rstrip(".").replace(".", ",")
    return (f'<div class="panel {css}"><div class="eyebrow">{title}</div><div class="qty">{headline}</div>'
            f'<div>{rate} шт./день · нужно {item.need} шт.</div>'
            f'<div class="track"><span style="width:{100*item.need/maximum:.3f}%"></span>'
            f'<i style="left:{100*stock/maximum:.3f}%"></i></div>'
            f'<div>Доступно {stock} шт.</div></div>')

st.html('<div class="pair">' + panel(a, "Все 7 дней", "") +
        panel(b, "Дни с товаром", "dark") + '</div>')
st.caption("Длина полосы показывает потребность. Черта отмечает доступный запас. Шкала общая.")
if b.shortage:
    st.warning(f"При таком темпе товара не хватит на {b.first_short}-й день. "
               f"Проверьте, можно ли получить {b.shortage} шт. раньше или переместить их с другого склада.")
else:
    st.success(f"При обоих сценариях запаса хватит. При оценке по дням с товаром запас к приёмке составит {b.balance} шт.")
if a == b:
    st.write("Обе оценки совпали. Пока товар был на полке, дни без продаж нужно учитывать.")
else:
    st.write(f"Один и тот же запас, разница в плане — **{b.need - a.need} шт.** "
             "Сравните с неделей, когда товар был на полке все семь дней. В выходные спрос может быть другим.")
with st.expander("Как проверить цифры"):
    st.write(f"48 делим на 7 или на число дней с товаром ({sum(x is not None for x in week)}). "
             f"Умножаем на {days} дн. и округляем вверх только итог. "
             "Приёмка в начале следующего дня. Промежуточных поступлений и страхового запаса нет. "
             "Считаем расход равномерным. Потребность до приёмки не равна заказу на следующий цикл.")
    st.write("Расчёт показывает последствия предположений. По этой неделе нельзя узнать, сколько покупателей ушло без товара.")
st.divider()
st.markdown("[Складские остатки в 1С](https://drandidis-ai.ru/solution-stock.html)　·　"
            "[Расчёт и тесты на GitHub](https://github.com/k2-predel/one-c-stockout-demo)　·　"
            "[План закупок](https://github.com/k2-predel/one-c-margin-assistant/tree/main/skills/one-c-demand-planner)")
st.caption("Только учебные данные. Калькулятор не запрашивает файлы, не подключается к 1С и не оформляет закупки.")
