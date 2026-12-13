import streamlit as st
import numpy as np
import pandas as pd
import altair as alt

from pathlib import Path
from pity_probs import char_roll_5star, weap_roll_5star

IMAGES = Path(__file__).resolve().parent.parent / 'images'


# Main title
def main(): 
    col1, col2 = st.columns([0.045, 0.28])
    
    with col1:
        st.image(str(IMAGES / 'gacha.png'))

    with col2:
        st.title('5★ Wish System Overview')
    
    st.markdown('### 🎲 Statistics of 5★ Drop Rates in Genshin Impact')
    
    st.markdown("""
        This feature visualises the probability of obtaining 5★ characters or weapons in Genshin Impact. It includes interactive charts showing the Probability Mass Function (PMF), Cumulative Distribution Function (CDF), and possible wish outcomes.
        
        Hover over the charts to view exact values, scroll to zoom in or out, and drag to explore different sections. Double-click to reset the chart.
        
        **To get started, select a banner from the dropdown menu below to view its probability distributions.**')
    """)
    
    topics = ['5★ Drop Rate for Permanent/Character Event Banners', 
              '5★ Drop Rate for Weapon Event Banners',
              'About']

    topic = st.selectbox('Select a banner: ', topics)

    st.markdown('---')

    if topic == topics[0]:
        pceb()
    elif topic == topics[1]:
        web()
    elif topic == topics[2]:
        about()


def cumulative_and_pmf(roll_dict):
    base = np.array(list(roll_dict.values()), dtype = float)
    # Probability that no 5★ has dropped before pull n
    survival = np.concatenate(([1.0], np.cumprod(1 - base)[:-1]))
    pmf = survival * base
    return np.cumsum(pmf), pmf


def line_chart(data, column, colour, selected, title, y_title, median = False):
    base = alt.Chart(data).encode(
        x = alt.X('Pulls:Q', title = 'Number of Pulls'),
        y = alt.Y(f'{column}:Q', title = y_title, axis = alt.Axis(format = '%'))
    )
    tooltip = [alt.Tooltip('Pulls:Q'), alt.Tooltip(f'{column}:Q', format = '.4%')]

    # Snaps to the pull number closest to the cursor
    hover = alt.selection_point(fields = ['Pulls'], nearest = True, on = 'pointerover', empty = False, clear = 'pointerout')

    line = base.mark_line(color = colour)
    targets = base.mark_point(opacity = 0).encode(tooltip = tooltip).add_params(hover)
    hover_point = base.mark_point(filled = True, size = 80, color = colour).encode(tooltip = tooltip).transform_filter(hover)

    marked = base.transform_filter(alt.datum.Pulls == selected)
    rule = marked.mark_rule(color = colour, strokeDash = [6, 4]).encode(y = alt.value(0), y2 = alt.value(380))
    point = marked.mark_point(filled = True, size = 100, color = 'black').encode(tooltip = tooltip)

    layers = [line, rule, point, targets, hover_point]

    if median:
        half = alt.Chart(pd.DataFrame({'y': [0.5], 'label': ['Median (50% chance)']}))
        layers.append(half.mark_rule(color = 'black', strokeDash = [2, 3]).encode(y = 'y:Q'))
        layers.append(half.mark_text(align = 'left', dx = 5, dy = -8).encode(x = alt.value(0), y = 'y:Q', text = 'label:N'))

    return alt.layer(*layers).properties(title = title, height = 380).interactive()


def banner_charts(roll_dict, item, default):
    hard_pity = len(roll_dict)
    cumulative, pmf = cumulative_and_pmf(roll_dict)
    data = pd.DataFrame({'Pulls': list(roll_dict), 'Base': list(roll_dict.values()), 'Cumulative': cumulative, 'PMF': pmf})

    sections = [
        ('Base Pull Rate', 'Base', 'blue', 'Probability', False,
        f'Select your current pity count (number of pulls since your last 5★ {item}) to see the probability of obtaining a 5★ {item} on your next pull:',
        'Probability of obtaining a 5★ {item} on pull {n}'),

        ('Cumulative Probability (CDF)', 'Cumulative', 'red', 'Cumulative Probability', True,
        f'Select how many pulls you want to make after your last 5★ {item} to see the cumulative probability of obtaining at least one 5★ {item} within that number of pulls:',
        'Probability of obtaining at least one 5★ {item} within {n} pull(s)'),

        ('Distribution of Successful Pulls (PMF)', 'PMF', 'green', 'Probability', False,
        f'Select a pull count after your last 5★ {item} to see the probability of your next 5★ {item} dropping on exactly that pull:',
        'Probability of obtaining your next 5★ {item} on pull {n}')
    ]

    for heading, column, colour, y_title, median, prompt, label in sections:
        st.markdown(f'### {heading}')
        n = st.slider(prompt, 1, hard_pity, default)
        text = label.format(item = item, n = n)
        st.metric(text, f'{data[column][n - 1]:.4%}')
        chart = line_chart(data, column, colour, n, f'{heading} (5★ {item})', y_title, median)
        st.altair_chart(chart, width = 'stretch')
        st.markdown('---')


# Permanent/Character Event Banner
def pceb():
    st.markdown('### Permanent/Character Event Banner Statistics:')

    st.markdown(
        'The probability of obtaining a 5★ Character depends on your current pity count (the number of pulls since your last 5★).'
    )

    st.markdown('- **Base Pity (Pulls 1–73):** Base drop rate of **0.6% per pull**.')
    st.markdown('- **Soft Pity (Pulls 74–89):** The probability of obtaining a 5★ Character increases with each additional pull.')
    st.markdown('- **Hard Pity (Pull 90):** A 5★ Character is guaranteed if you have not obtained one earlier.')

    st.markdown('&nbsp;')

    st.markdown('### Understanding the Graphs')

    st.markdown(
        '- **Base Pull Rate:** Shows the probability of obtaining a 5★ Character on your next pull, based on your current pity count.'
    )
    st.markdown(
        '- **Cumulative Probability (CDF):** Shows the probability of obtaining at least one 5★ Character by or before a given pull.'
    )
    st.markdown(
        '- **Distribution of Successful Pulls (PMF):** Shows the probability of obtaining your next 5★ Character on each specific pull, helping identify which pull counts are most likely to result in a 5★ drop.'
    )

    st.markdown('---')

    banner_charts(char_roll_5star, 'Character', 30)


# Weapon Event Banner
def web():
    st.markdown('### Weapon Event Banner Statistics:')

    st.markdown(
        'The probability of obtaining a 5★ Weapon depends on your current pity count (the number of pulls since your last 5★).'
    )

    st.markdown('- **Base Pity (Pulls 1–62):** Base drop rate of **0.7% per pull**.')
    st.markdown('- **Soft Pity (Pulls 63–76):** The probability of obtaining a 5★ Weapon increases with each additional pull.')
    st.markdown('- **Hard Pity (Pull 77):** A 5★ Weapon is guaranteed if you have not obtained one earlier.')

    st.markdown('&nbsp;')

    st.markdown('### Understanding the Graphs')

    st.markdown(
        '- **Base Pull Rate:** Shows the probability of obtaining a 5★ Weapon on your next pull, based on your current pity count.'
    )
    st.markdown(
        '- **Cumulative Probability (CDF):** Shows the probability of obtaining at least one 5★ Weapon by or before a given pull.'
    )
    st.markdown(
        '- **Distribution of Successful Pulls (PMF):** Shows the probability of obtaining your next 5★ Weapon on each specific pull, helping identify which pull counts are most likely to result in a 5★ drop.'
    )

    st.markdown('---')

    banner_charts(weap_roll_5star, 'Weapon', 25)



# About the app   
def about(): 
    st.markdown('### Resources used:')
    st.markdown('This web application builds on the statistical models from the following social media posts:')
    st.markdown("- [**Statistical model for Genshin Impact's droprates - Post on HoYoLAB Forums by Sengalev, original by Cgg**](https://www.hoyolab.com/article/497840)")
    st.markdown('This infographic post on **Reddit** provides a simplified overview of what this app aims to illustrate that may be easier to understand for some:')
    st.markdown("- [**Soft and hard pity explained based on 24M wishes - Post on r/Genshin_Impact by u/chaos-kaizer**](https://www.reddit.com/r/Genshin_Impact/comments/o9v0c0/soft_and_hard_pity_explained_based_on_24m_wishes)")


if __name__ == "__main__":
    st.set_page_config(page_title = '5★ Wish System Overview')
    main()
