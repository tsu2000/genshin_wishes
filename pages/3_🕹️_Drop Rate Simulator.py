import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import altair as alt
import numpy as np

from pathlib import Path

from pity_probs import char_roll_5star, char_roll_4star, weap_roll_5star, weap_roll_4star
from streamlit_extras.badges import badge
from typing import Dict

IMAGES = Path(__file__).resolve().parent.parent / 'images'
MAX_BARS = 30


def main():
    col1, col2 = st.columns([0.045, 0.28])
    
    with col1:
        st.image(str(IMAGES / 'simulation_2.png'))

    with col2:
        st.title('Drop Rate Simulator')

    st.markdown('### 🕹️ 3★/4★/5★ Wish Outcome Simulator')

    st.markdown("""
        This feature simulates Genshin Impact wish outcomes based on the game's theoretical drop rates and your chosen settings. It accounts for 3★ weapons, 4★ and 5★ drops, pity counters, and guarantee mechanics.

        The simulation follows the game's wish priority: a 5★ drop takes precedence over a 4★ drop, even when a 4★ drop is guaranteed.

        **Understanding your pity count:**

        To determine your current pity, check your Wish History for the relevant banner:

        - **5★ Pity:** Count the number of wishes since your last 5★ item, then add 1.
        - **4★ Pity:** Count the number of wishes since your last 4★ or higher item, then add 1.

        Pity starts at 1, not 0. For example, if you have made 30 wishes since your last 5★, your current 5★ pity is 31.

        Enter your current pity and other wish settings into the simulator to estimate your possible outcomes.
    """)

    st.markdown('---')

    st.markdown('### User inputs:')    

    banner_select = st.selectbox('Choose a banner:', ['Character Event/Standard Banner', 'Weapon Event Banner'])
    bt = 'character' if banner_select == 'Character Event/Standard Banner' else 'weapon'

    col1, col2, col3 = st.columns(3)
    max_pity_5star = 90 if bt == 'character' else 77
    max_pity_4star = 10 if bt == 'character' else 9
    with col1:
        wishes_count = st.number_input('Enter number of wishes you have:', value = 100, min_value = 1, max_value = 10000)
    with col2:
        pity_count_5star =  st.number_input('Enter current 5★ pity you are at:', value = 1, min_value = 1, max_value = max_pity_5star)
    with col3:
        pity_count_4star =  st.number_input('Enter current 4★ pity you are at:', value = 1, min_value = 1, max_value = max_pity_4star)
    num_simulations = st.slider('Select number of iterations for the simulation:', value = 10000, min_value = 100, max_value = 100000)

    final_sim = combined_freq_graph(n_iter = num_simulations, pity_4 = pity_count_4star, pity_5 = pity_count_5star, banner_type = bt, num_wishes = wishes_count)

    st.markdown(f'### Wish distribution - {banner_select}')
    st.altair_chart(final_sim[0], width = 'stretch')

    st.markdown('### DataFrame Results:')
    st.dataframe(final_sim[1], width = 'stretch')

    st.markdown('### Comprehensive summary statistics for all rarity drops:')

    def describe_rarity(star):
        df = final_sim[1][[star, 'Count']]
        result = pd.Series([x for index, row in df.iterrows() for x in [row[star]] * row['Count']])

        summary = result.describe().to_dict()

        # Find median and mode
        mode = result.mode().values[0]

        # Add median and mode to summary statistics
        summary.update({'mode': mode})
        summary_stats = pd.Series(summary).to_frame().rename(columns = {0: star})

        return summary_stats

    df = pd.concat([describe_rarity('3★'), describe_rarity('4★'), describe_rarity('5★')], axis = 1).T

    st.plotly_chart(summary_table(df), width = 'stretch')

    st.markdown('---')


def simulate_rolls(prob_4: Dict[int, float], prob_5: Dict[int, float], pity_4: int, pity_5: int, num_rolls: int, num_iter: int) -> np.ndarray:
    '''
    Simulates the number of 3★, 4★ and 5★ drops obtained from a number of gacha rolls, running all iterations at once.

    Args:
        prob_4 (Dict[int, float]): Probability of a 4★ drop at the nth pull after the previous 4★ drop.
        prob_5 (Dict[int, float]): Probability of a 5★ drop at the nth pull after the previous 5★ drop.
        pity_4 (int): The user's current 4★ pity.
        pity_5 (int): The user's current 5★ pity.
        num_rolls (int): The number of gacha rolls in each iteration.
        num_iter (int): The number of iterations.

    Returns:
        np.ndarray: An array of shape (num_iter, 3) with the 3★, 4★ and 5★ counts of each iteration.
    '''
    # Index 0 is unused so that pity can be used directly as an index
    p4 = np.array([0] + [prob_4[n] for n in sorted(prob_4)], dtype = float)
    p5 = np.array([0] + [prob_5[n] for n in sorted(prob_5)], dtype = float)
    max_pity_4 = len(p4) - 1

    rng = np.random.default_rng()
    pity4 = np.full(num_iter, pity_4)
    pity5 = np.full(num_iter, pity_5)
    count4 = np.zeros(num_iter, dtype = int)
    count5 = np.zeros(num_iter, dtype = int)

    for _ in range(num_rolls):
        roll = rng.random(num_iter)
        rate5 = p5[pity5]

        is5 = roll < rate5
        # The 4★ rate sits on top of the 5★ rate, with 5★ taking priority
        is4 = ~is5 & (roll < rate5 + p4[pity4])

        count5 += is5
        count4 += is4

        # Every pull advances the pity of the rarities not obtained. A guaranteed 4★
        # displaced by a 5★ carries over to the next pull
        pity5 = np.where(is5, 1, pity5 + 1)
        pity4 = np.where(is4, 1, np.minimum(pity4 + 1, max_pity_4))

    return np.column_stack((num_rolls - count4 - count5, count4, count5))


def simulation(num_iter: int, banner_type: str, start_pity_4: int, start_pity_5: int, wish_count: int) -> pd.DataFrame:
    if banner_type == 'character':
        prob_4, prob_5 = char_roll_4star, char_roll_5star
        
    elif banner_type == 'weapon':
        prob_4, prob_5 = weap_roll_4star, weap_roll_5star

    results = simulate_rolls(prob_4, prob_5, start_pity_4, start_pity_5, wish_count, num_iter)

    df = pd.DataFrame(results, columns = ['3★', '4★', '5★']).value_counts().reset_index(name = 'Count')
    df.insert(0, '3★/4★/5★', df['3★'].astype(str) + '/' + df['4★'].astype(str) + '/' + df['5★'].astype(str))
    df['Prob'] = df['Count'] / num_iter

    return df


def combined_freq_graph(n_iter: int, pity_4: int, pity_5: int, banner_type: str, num_wishes: int):
    '''
    A function that simulates the number of 3★, 4★ and 5★ drops obtained from a specified number of gacha rolls.

    Args:
        n_iter (int): The specified number of iterations for the simulation to run.
        pity_4 (int): The user's current number of pulls since the last 4★ drop. Cannot be higher than the number of rolls for a guaranteed drop.
        pity_5 (int): The user's current number of pulls since the last 5★ drop. Cannot be higher than the number of rolls for a guaranteed drop.
        banner_type (str): The type of banner which determines its respective probability distribution. 'character' for Character Event/Standard Banner and 'weapon' for Weapon Event Banner.
        num_wishes (int): The number of wishes a player currently plans to simulate the odds for.

    Returns:
        LayerChart: An altair object which is basically a bar graph showing the frequency rate of outputs totalling the number of specified iterations.
    '''

    source = simulation(n_iter, banner_type, pity_4, pity_5, num_wishes)

    bars = alt.Chart(source.head(MAX_BARS)).mark_bar().encode(
        x = 'Count',
        y = alt.Y('3★/4★/5★', sort = alt.EncodingSortField('Count', op='sum', order='descending')),
        tooltip = [alt.Tooltip('Count', format = 'd'), 
                alt.Tooltip('Prob', format = '.2%')],
        color = alt.Color('Prob', scale = alt.Scale(scheme = 'blues'), legend = None)
    ).properties(
        title = f"Most common 3★/4★/5★ outcomes with {num_wishes} wishes - (Simulation of n = {n_iter})",
        height = alt.Step(20)
    )

    text = bars.mark_text(
        align = 'center',
        baseline = 'middle',
        dx = 15
    ).encode(
        text = alt.Text('Count', format = 'd'),
        color = alt.value('black')
    )

    chart = (bars + text).configure_title(
        fontSize = 15,
        offset = 15,
        anchor = 'middle'
    ).configure_axisY(
        titlePadding = 20,
    ).configure_axisX(
        titlePadding = 20
    )

    # Show the chart
    return chart, source


def summary_table(data: pd.DataFrame):
    fig = go.Figure(data = [go.Table(columnwidth = [2, 1.75],
                            header = dict(values = ['Rarity', 'Count', 'Mean', 'Std Dev', 'Min', '25%', 'Median', '75%', 'Max', 'Mode'],
                                            fill_color = ['maroon', 'navy'],
                                            line_color = 'black',
                                            font = dict(color = 'white', size = 14),
                                            height = 27.5),
                            cells = dict(values = [data.index, data['count'], round(data['mean'], 4), round(data['std'], 4), data['min'], data['25%'], data['50%'], data['75%'], data['max'], data['mode']], 
                                        fill_color = ['mistyrose', 'gainsboro'],
                                        line_color = 'black',
                                        align = ['center', 'right'],
                                        font = dict(color = 'black', size = 14),
                                        height = 27.5))])
    fig.update_layout(height = 120, margin = dict(l = 5, r = 5, t = 5, b = 5))
    return fig


if __name__ == "__main__":
    st.set_page_config(page_title = 'Drop Rate Simulator')
    main()
