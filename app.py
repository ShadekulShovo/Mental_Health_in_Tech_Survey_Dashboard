
import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page Configuration
st.set_page_config(
    page_title="Mental Health in Tech Survey Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. Load Dataset
@st.cache_data
def load_data():
    df = pd.read_csv('dashboard_df.csv')
    # Ensure age is numeric and drop invalid ages for clean filtering
    df['Age'] = pd.to_numeric(df['Age'], errors='coerce')
    df = df.dropna(subset=['Age'])
    return df

df = load_data()

# 3. Sidebar Filters
st.sidebar.title("Dashboard Filters")
st.sidebar.markdown("Adjust the parameters below to filter the survey data.")

# Age Filter
min_age = int(df['Age'].min())
max_age = int(df['Age'].max())
age_range = st.sidebar.slider(
    "Select Age Range",
    min_value=min_age,
    max_value=max_age,
    value=(min_age, max_value)
)

# Gender Group Filter
gender_options = sorted(list(df['Gender_Group'].dropna().unique()))
selected_genders = st.sidebar.multiselect(
    "Select Gender Group(s)",
    options=gender_options,
    default=gender_options
)

# Country Filter
country_options = sorted(list(df['Country'].dropna().unique()))
selected_countries = st.sidebar.multiselect(
    "Select Country / Countries",
    options=country_options,
    default=country_options
)

# Apply Filters to Dataframe
filtered_df = df[
    (df['Age'].between(age_range[0], age_range[1])) &
    (df['Gender_Group'].isin(selected_genders)) &
    (df['Country'].isin(selected_countries))
]

# 4. Main Title and Intro
st.title("🧠 Mental Health in Tech Survey Dashboard")
st.markdown("An interactive analysis of mental health attitudes and treatment seeking behaviors in the tech sector.")
st.markdown("---")

# 5. KPI Cards
col1, col2, col3 = st.columns(3)

with col1:
    total_responses = len(filtered_df)
    st.metric(label="Total Responses", value=f"{total_responses:,}")

with col2:
    if total_responses > 0:
        treatment_rate = (filtered_df['treatment'] == 'Yes').mean() * 100
        st.metric(label="Sought Treatment Rate", value=f"{treatment_rate:.1f}%")
    else:
        st.metric(label="Sought Treatment Rate", value="N/A")

with col3:
    if total_responses > 0:
        family_history_rate = (filtered_df['family_history'] == 'Yes').mean() * 100
        st.metric(label="Family History Rate", value=f"{family_history_rate:.1f}%")
    else:
        st.metric(label="Family History Rate", value="N/A")

st.markdown("---")

# 6. Check if data is empty after filtering
if filtered_df.empty:
    st.warning("No data available with the current filter selections. Please expand your filters in the sidebar.")
else:
    # 7. Visualizations Section
    treatment_order = ['Yes', 'No']

    # Visual 1 & 2 side by side
    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        # Treatment seeking by Family History
        fam_hist_df = filtered_df.groupby(['family_history', 'treatment']).size().reset_index(name='count')
        if not fam_hist_df.empty:
            fam_hist_df['percentage'] = fam_hist_df.groupby('family_history')['count'].transform(lambda x: (x / x.sum()) * 100)

            fig_family = px.bar(
                fam_hist_df,
                x='family_history',
                y='percentage',
                color='treatment',
                barmode='group',
                category_orders={'treatment': treatment_order},
                title='Treatment Seeking by Family History of Mental Illness',
                labels={'family_history': 'Family History of Mental Illness', 'percentage': 'Percentage (%)', 'treatment': 'Sought Treatment'},
                color_discrete_map={'Yes': '#2ca02c', 'No': '#d62728'},
                text=fam_hist_df['percentage'].round(1).astype(str) + '%'
            )
            fig_family.update_traces(textposition='outside')
            fig_family.update_layout(yaxis_ticksuffix='%', height=450)
            st.plotly_chart(fig_family, use_container_width=True)
        else:
            st.info("Insufficient data for Family History chart.")

    with chart_col2:
        # Treatment seeking by Work Interference
        work_int_df = filtered_df.groupby(['work_interfere', 'treatment']).size().reset_index(name='count')
        if not work_int_df.empty:
            work_int_df['percentage'] = work_int_df.groupby('work_interfere')['count'].transform(lambda x: (x / x.sum()) * 100)

            fig_work = px.bar(
                work_int_df,
                x='work_interfere',
                y='percentage',
                color='treatment',
                barmode='group',
                category_orders={
                    'work_interfere': ['Often', 'Sometimes', 'Rarely', 'Never', 'Not answered', 'Unknown'],
                    'treatment': treatment_order
                },
                title='Treatment Seeking by Work Interference Level',
                labels={'work_interfere': 'Work Interference Level', 'percentage': 'Percentage (%)', 'treatment': 'Sought Treatment'},
                color_discrete_map={'Yes': '#1f77b4', 'No': '#ff7f0e'},
                text=work_int_df['percentage'].round(1).astype(str) + '%'
            )
            fig_work.update_traces(textposition='outside')
            fig_work.update_layout(yaxis_ticksuffix='%', height=450)
            st.plotly_chart(fig_work, use_container_width=True)
        else:
            st.info("Insufficient data for Work Interference chart.")

    st.markdown("---")

    # Visual 3: Full-width stacked bar chart for Gender groups
    gender_grp_df = filtered_df.groupby(['Gender_Group', 'treatment']).size().reset_index(name='count')
    if not gender_grp_df.empty:
        gender_grp_df['percentage'] = gender_grp_df.groupby('Gender_Group')['count'].transform(lambda x: (x / x.sum()) * 100)

        fig_gender = px.bar(
            gender_grp_df,
            y='Gender_Group',
            x='percentage',
            color='treatment',
            barmode='stack',
            category_orders={'treatment': treatment_order},
            title='Treatment Seeking Distribution across Gender Groups',
            labels={'Gender_Group': 'Gender Group', 'percentage': 'Percentage (%)', 'treatment': 'Sought Treatment'},
            color_discrete_map={'Yes': '#9467bd', 'No': '#bcbd22'},
            text=gender_grp_df['percentage'].round(1).astype(str) + '%'
        )
        fig_gender.update_traces(textposition='inside')
        fig_gender.update_layout(xaxis_ticksuffix='%', height=400)
        st.plotly_chart(fig_gender, use_container_width=True)
    else:
        st.info("Insufficient data for Gender Group chart.")
