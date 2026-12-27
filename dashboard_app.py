
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Zippto Night Owl",
    page_icon="🌙",
    layout="wide"
)

base = Path(__file__).resolve().parent

# Dashboard styling
st.markdown("""
<style>
.stApp {
    background: radial-gradient(
        ellipse at top right,
        #48205b 0%, transparent 40%
    ), linear-gradient(
        135deg, #0b101c, #101827, #132b50
    );
    color: white;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 1rem;
}

[data-testid="stMetric"] {
    background: #15243A;
    border: 1px solid #52647A;
    border-radius: 10px;
    padding: 20px;
    text-align: center;
}

[data-testid="stMetricLabel"] {
    color: #94A3B8;
    justify-content: center;
}

[data-testid="stMetricValue"] {
    color: white;
    justify-content: center;
}

[data-testid="stPlotlyChart"] {
    background: #15243A;
    border-radius: 10px;
    padding: 5px;
}

h1, h2, h3 {
    color: #38BDF8 !important;
}
</style>
""", unsafe_allow_html=True)


# Load dashboard data
@st.cache_data
def load_data():
    df = pd.read_csv(
        base / "data/processed/dashboard_summary.csv"
    )

    df["order_date_ist"] = pd.to_datetime(
        df["order_date_ist"]
    )

    return df


df = load_data()


# Header and logo
logo, heading = st.columns(
    [1, 25],
    gap="small",
    vertical_alignment="center"
)

with logo:
    st.image(
        str(base / "dashboard/moon.webp"),
        width=100
    )

with heading:
    st.markdown("""
    <h1 style="margin:0;">ZIPPTO NIGHT OWL</h1>
    <p style="color:#94A3B8;">
    Executive Intelligence Dashboard
    </p>
    """, unsafe_allow_html=True)


# Dashboard navigation
page = st.radio(
    "Dashboard Pages",
    [
        "Executive Overview",
        "Demand & Operations",
        "Unit Economics",
        "A/B Experiment",
        "A/B Segment Details"
    ],
    horizontal=True,
    label_visibility="collapsed"
)


# Dashboard layout
main, filters = st.columns([5, 1.2])

dates = (
    pd.Timestamp("2026-09-28").date(),
    pd.Timestamp("2026-11-23").date()
)

cities = sorted(df["city_clean"].unique())
bands = ["Day", "Night"]
trend_type = "Monthly"

with filters:

    if page in [
        "Executive Overview",
        "Demand & Operations",
        "Unit Economics"
    ]:

        st.subheader("Filters")

        dates = st.date_input(
            "Select Date Range",
            value=dates,
            min_value=pd.Timestamp("2026-09-28").date(),
            max_value=pd.Timestamp("2026-11-23").date()
        )

        cities = st.multiselect(
            "Select City",
            sorted(df["city_clean"].unique()),
            default=cities
        )

        bands = st.multiselect(
            "Select Daypart",
            ["Day", "Night"],
            default=bands
        )

        if page == "Executive Overview":

            trend_type = st.radio(
                "Order Trend",
                ["Monthly", "Weekly"],
                horizontal=True
            )

    elif page == "A/B Experiment":

        st.subheader("Experiment")
        st.info("Full experiment results")

    elif page == "A/B Segment Details":

        st.subheader("Filters")


if len(dates) != 2:
    st.info("Select a complete date range.")
    st.stop()


filtered = df[
    (df["order_date_ist"].dt.date >= dates[0]) &
    (df["order_date_ist"].dt.date <= dates[1]) &
    (df["city_clean"].isin(cities)) &
    (df["hour_band"].isin(bands))
].copy()


# KPI calculations
total_orders = filtered["total_orders"].sum()
gross_gmv = filtered["gross_gmv"].sum()
net_gmv = filtered["net_gmv"].sum()
net_revenue = filtered["net_revenue"].sum()

calendar_days = (dates[1] - dates[0]).days + 1

fixed_cost = (
    len(cities) * 4 * calendar_days * 2300
    if "Night" in bands else 0
)

final_cm = filtered["variable_cm"].sum() - fixed_cost

aov = gross_gmv / total_orders if total_orders else 0

cm_pct = (
    final_cm / net_revenue * 100
    if net_revenue else 0
)


# Common chart style
colors = {
    "Day": "#38BDF8",
    "Night": "#A78BFA"
}


def style_chart(fig, height=300):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#15243A",
        plot_bgcolor="#15243A",
        font_color="#FFFFFF",
        height=height,
        margin=dict(l=20, r=25, t=55, b=30),
        title_font_size=15
    )

    return fig


# Main dashboard content
with main:

    # PAGE 1: EXECUTIVE OVERVIEW
    if page == "Executive Overview":

        k1, k2, k3, k4 = st.columns(4)

        k1.metric("Total Orders", f"{total_orders:,}")
        k2.metric("AOV", f"₹{aov:,.2f}")
        k3.metric("Net GMV", f"₹{net_gmv/1e6:.2f}M")
        k4.metric("CM %", f"{cm_pct:.2f}%")

        if filtered.empty:
            st.warning("No delivered orders for these filters.")
            st.stop()

        left, right = st.columns([1, 2])

        # Day vs Night donut chart
        with left:

            day_night = filtered.groupby(
                "hour_band"
            )["total_orders"].sum().reset_index()

            fig = px.pie(
                day_night,
                names="hour_band",
                values="total_orders",
                hole=0.65,
                title="Day vs Night Orders",
                color="hour_band",
                color_discrete_map=colors
            )

            fig.update_traces(
                textinfo="percent",
                textposition="outside"
            )

            fig.add_annotation(
                text=f"{total_orders:,}",
                x=0.5,
                y=0.5,
                showarrow=False,
                font_size=18
            )

            st.plotly_chart(
                style_chart(fig, 340),
                use_container_width=True
            )

        # Monthly and weekly trend
        with right:

            filtered["week_start"] = (
                filtered["order_date_ist"]
                - pd.to_timedelta(
                    filtered["order_date_ist"].dt.weekday,
                    unit="D"
                )
            )

            if trend_type == "Monthly":

                filtered["period"] = (
                    filtered["week_start"]
                    .dt.to_period("M").dt.to_timestamp()
                )

            else:
                filtered["period"] = filtered["week_start"]

            trend = filtered.groupby(
                "period"
            )["total_orders"].sum().reset_index()

            fig = px.area(
                trend,
                x="period",
                y="total_orders",
                title=f"{trend_type} Order Trend",
                markers=True,
                color_discrete_sequence=["#38BDF8"]
            )

            fig.update_traces(
                line_shape="spline",
                fillcolor="rgba(56,189,248,0.35)"
            )

            fig.update_xaxes(
                tickmode="array",
                tickvals=trend["period"].tolist(),
                tickformat=(
                    "%b %Y"
                    if trend_type == "Monthly"
                    else "%d %b"
                )
            )

            fig.update_layout(
                xaxis_title="",
                yaxis_title="Total Orders"
            )

            st.plotly_chart(
                style_chart(fig, 340),
                use_container_width=True
            )

        # City-wise performance
        city = filtered.groupby(
            "city_clean"
        )["total_orders"].sum().reset_index()

        city = city.sort_values("total_orders")

        fig = px.bar(
            city,
            x="total_orders",
            y="city_clean",
            orientation="h",
            text="total_orders",
            title="City-wise Order Performance",
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_traces(
            textposition="outside",
            cliponaxis=False
        )

        fig.update_layout(
            xaxis_title="Total Orders",
            yaxis_title=""
        )

        st.plotly_chart(
            style_chart(fig, 280),
            use_container_width=True
        )


    # PAGE 2: DEMAND AND OPERATIONS
    elif page == "Demand & Operations":

        ops = pd.read_csv(
            base / "data/processed/dashboard_operations.csv"
        )

        ops["order_date_ist"] = pd.to_datetime(
            ops["order_date_ist"]
        )

        ops = ops[
            (ops["order_date_ist"].dt.date >= dates[0]) &
            (ops["order_date_ist"].dt.date <= dates[1]) &
            (ops["city_clean"].isin(cities)) &
            (ops["hour_band"].isin(bands))
        ]

        avg_delivery = (
            filtered["delivery_minutes"].sum() / total_orders
            if total_orders else 0
        )

        late_rate = (
            (total_orders - filtered["on_time_orders"].sum())
            / total_orders * 100
            if total_orders else 0
        )

        attempts = ops["total_attempts"].sum()

        cancel_rate = (
            ops["cancelled_orders"].sum() / attempts * 100
            if attempts else 0
        )

        refund_rate = (
            -filtered["refund_gmv"].sum() / gross_gmv * 100
            if gross_gmv else 0
        )

        repeat = pd.read_csv(
            base / "data/processed/dashboard_repeat.csv"
        )

        repeat_value = "N/A"

        if len(cities) in [1, 4] and "Night" in bands:

            city_name = (
                "All" if len(cities) == 4 else cities[0]
            )

            rate = repeat.loc[
                repeat["city"] == city_name,
                "repeat_rate"
            ].iloc[0]

            repeat_value = f"{rate:.2f}%"

        # Operations KPI cards
        k1, k2, k3, k4, k5 = st.columns(5)

        k1.metric(
            "Avg Delivery Time",
            f"{avg_delivery:.2f} min" if total_orders else "N/A"
        )

        k2.metric(
            "Late Delivery Rate",
            f"{late_rate:.2f}%" if total_orders else "N/A"
        )

        k3.metric(
            "Cancellation Rate",
            f"{cancel_rate:.2f}%" if attempts else "N/A"
        )

        k4.metric(
            "Refund Rate",
            f"{refund_rate:.2f}%" if gross_gmv else "N/A"
        )

        k5.metric(
            "Night Repeat Rate",
            repeat_value
        )

        st.caption(
            "Night repeat rate uses the full launch period "
            "and supports one city or all cities."
        )

        if filtered.empty:
            st.warning("No delivered orders for these filters.")
            st.stop()

        # Hourly demand heatmap
        filtered["weekday"] = (
            filtered["order_date_ist"].dt.day_name()
        )

        weekdays = [
            "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday", "Sunday"
        ]

        heatmap = filtered.pivot_table(
            index="weekday",
            columns="order_hour_ist",
            values="total_orders",
            aggfunc="sum",
            fill_value=0
        )

        heatmap = heatmap.reindex(
            index=weekdays,
            columns=range(24),
            fill_value=0
        )

        fig = px.imshow(
            heatmap,
            aspect="auto",
            color_continuous_scale=[
                "#15243A",
                "#2563EB",
                "#38BDF8"
            ],
            title="Order Demand Heatmap",
            labels={
                "x": "Hour of Day",
                "y": "Day of Week",
                "color": "Orders"
            }
        )

        fig.update_xaxes(
            tickmode="linear",
            dtick=1
        )

        st.plotly_chart(
            style_chart(fig, 350),
            use_container_width=True
        )

        left, right = st.columns(2)

        # City-wise on-time delivery
        with left:

            sla = filtered.groupby(
                "city_clean"
            ).agg(
                total_orders=("total_orders", "sum"),
                on_time_orders=("on_time_orders", "sum")
            ).reset_index()

            sla["on_time_rate"] = (
                sla["on_time_orders"]
                / sla["total_orders"] * 100
            )

            sla = sla.sort_values("on_time_rate")

            fig = px.bar(
                sla,
                x="on_time_rate",
                y="city_clean",
                orientation="h",
                text="on_time_rate",
                title="City-wise On-Time Delivery",
                color_discrete_sequence=["#38BDF8"]
            )

            fig.update_traces(
                texttemplate="%{text:.2f}%",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(
                xaxis_title="On-Time Delivery %",
                yaxis_title="",
                xaxis_range=[0, 110]
            )

            st.plotly_chart(
                style_chart(fig, 320),
                use_container_width=True
            )

        # Weekday vs Weekend hourly demand
        with right:

            filtered["day_type"] = (
                filtered["order_date_ist"]
                .dt.weekday.map(
                    lambda x: "Weekend" if x >= 5
                    else "Weekday"
                )
            )

            calendar = pd.date_range(
                dates[0],
                dates[1],
                freq="D"
            )

            weekday_count = (calendar.weekday < 5).sum()
            weekend_count = (calendar.weekday >= 5).sum()

            day_counts = {
                "Weekday": weekday_count,
                "Weekend": weekend_count
            }

            hourly = filtered.groupby(
                ["day_type", "order_hour_ist"]
            )["total_orders"].sum().reset_index()

            active_types = [
                name for name, count in day_counts.items()
                if count > 0
            ]

            full_index = pd.MultiIndex.from_product(
                [active_types, range(24)],
                names=["day_type", "order_hour_ist"]
            )

            hourly = hourly.set_index(
                ["day_type", "order_hour_ist"]
            ).reindex(
                full_index,
                fill_value=0
            ).reset_index()

            hourly["avg_orders"] = (
                hourly["total_orders"]
                / hourly["day_type"].map(day_counts)
            )

            fig = px.line(
                hourly,
                x="order_hour_ist",
                y="avg_orders",
                color="day_type",
                markers=True,
                title="Weekday vs Weekend Demand",
                color_discrete_map={
                    "Weekday": "#38BDF8",
                    "Weekend": "#A78BFA"
                }
            )

            fig.update_layout(
                xaxis_title="Hour of Day",
                yaxis_title="Average Daily Orders",
                legend_title=""
            )

            fig.update_xaxes(dtick=2)

            st.plotly_chart(
                style_chart(fig, 320),
                use_container_width=True
            )


    # PAGE 3: UNIT ECONOMICS
 
    elif page == "Unit Economics":

        import plotly.graph_objects as go
        import math

        rider_cost = filtered["rider_cost"].sum()
        packaging_cost = filtered["packaging_cost"].sum()

        total_cost = (
            rider_cost + packaging_cost + fixed_cost
        )

        revenue_per_order = (
            net_revenue / total_orders
            if total_orders else 0
        )

        cost_per_order = (
            total_cost / total_orders
            if total_orders else 0
        )

        cm_per_order = (
            final_cm / total_orders
            if total_orders else 0
        )

        # Night break-even calculation
        night_data = df[
            (df["order_date_ist"].dt.date >= dates[0]) &
            (df["order_date_ist"].dt.date <= dates[1]) &
            (df["city_clean"].isin(cities)) &
            (df["hour_band"] == "Night")
        ]

        night_orders = night_data["total_orders"].sum()

        night_variable_cm = night_data["variable_cm"].sum()

        night_fixed_cost = (
            len(cities) * 4 * calendar_days * 2300
        )

        night_cm_per_order = (
            night_variable_cm / night_orders
            if night_orders else 0
        )

        break_even = (
            math.ceil(
                night_fixed_cost / night_cm_per_order
            )
            if night_cm_per_order > 0 else None
        )

        # KPI cards
        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Net Revenue / Order",
            f"₹{revenue_per_order:.2f}" if total_orders else "N/A"
        )

        k2.metric(
            "Cost / Order",
            f"₹{cost_per_order:.2f}" if total_orders else "N/A"
        )

        k3.metric(
            "CM / Order",
            f"₹{cm_per_order:.2f}" if total_orders else "N/A"
        )

        k4.metric(
            "Night Break-even Orders",
            f"{break_even:,}" if break_even is not None else "N/A"
        )

        st.caption(
            "Night break-even uses selected cities and dates, "
            "independent of the daypart filter."
        )

        if filtered.empty:
            st.warning("No delivered orders for these filters.")
            st.stop()

        left, right = st.columns(2)

        # Contribution margin waterfall
        with left:

            fig = go.Figure(go.Waterfall(
                x=[
                    "Net Revenue",
                    "Rider Cost",
                    "Packaging",
                    "Fixed Cost",
                    "Final CM"
                ],
                measure=[
                    "absolute",
                    "relative",
                    "relative",
                    "relative",
                    "total"
                ],
                y=[
                    net_revenue,
                    -rider_cost,
                    -packaging_cost,
                    -fixed_cost,
                    0
                ],
                text=[
                    f"₹{net_revenue/1e6:.2f}M",
                    f"-₹{rider_cost/1e6:.2f}M",
                    f"-₹{packaging_cost/1e6:.2f}M",
                    f"-₹{fixed_cost/1e6:.2f}M",
                    f"₹{final_cm/1e6:.2f}M"
                ],
                textposition="outside",
                increasing={
                    "marker": {"color": "#38BDF8"}
                },
                decreasing={
                    "marker": {"color": "#F87171"}
                },
                totals={
                    "marker": {"color": "#A78BFA"}
                }
            ))

            fig.update_layout(
                title="Contribution Margin Waterfall",
                showlegend=False
            )

            st.plotly_chart(
                style_chart(fig, 360),
                use_container_width=True
            )

        # City profitability analysis
        city_pnl = filtered.groupby(
            ["city_clean", "hour_band"]
        ).agg(
            total_orders=("total_orders", "sum"),
            net_gmv=("net_gmv", "sum"),
            variable_cm=("variable_cm", "sum")
        ).reset_index()

        city_pnl["fixed_cost"] = (
            city_pnl["hour_band"].map(
                lambda x: 4 * calendar_days * 2300
                if x == "Night" else 0
            )
        )

        city_pnl["final_cm"] = (
            city_pnl["variable_cm"]
            - city_pnl["fixed_cost"]
        )

        city_pnl["cm_per_order"] = (
            city_pnl["final_cm"]
            / city_pnl["total_orders"]
        )

        # City profitability scatter plot
        with right:

            city_total = filtered.groupby(
                "city_clean"
            ).agg(
                total_orders=("total_orders", "sum"),
                net_gmv=("net_gmv", "sum"),
                variable_cm=("variable_cm", "sum")
            ).reset_index()

            city_total["fixed_cost"] = (
                4 * calendar_days * 2300
                if "Night" in bands else 0
            )

            city_total["cm_per_order"] = (
                (
                    city_total["variable_cm"]
                    - city_total["fixed_cost"]
                ) / city_total["total_orders"]
            )

            city_total["bubble_size"] = (
                city_total["net_gmv"].clip(lower=0)
            )

            fig = px.scatter(
                city_total,
                x="total_orders",
                y="cm_per_order",
                size="bubble_size",
                color="city_clean",
                text="city_clean",
                title="City Profitability Analysis",
                size_max=45
            )

            fig.update_traces(
                textposition="top center"
            )

            fig.add_hline(
                y=0,
                line_dash="dash",
                line_color="#94A3B8"
            )

            fig.update_layout(
                xaxis_title="Total Orders",
                yaxis_title="CM per Order (₹)",
                showlegend=False
            )

            st.plotly_chart(
                style_chart(fig, 360),
                use_container_width=True
            )

        # Day vs Night city profitability
        fig = px.bar(
            city_pnl,
            x="city_clean",
            y="cm_per_order",
            color="hour_band",
            barmode="group",
            text="cm_per_order",
            title="City-wise Day vs Night Contribution Margin",
            color_discrete_map=colors
        )

        fig.update_traces(
            texttemplate="₹%{text:.2f}",
            textposition="outside",
            cliponaxis=False
        )

        fig.add_hline(
            y=0,
            line_color="#94A3B8"
        )

        fig.update_layout(
            xaxis_title="",
            yaxis_title="CM per Order (₹)",
            legend_title=""
        )

        st.plotly_chart(
            style_chart(fig, 340),
            use_container_width=True
        )


    # PAGE 4: A/B EXPERIMENT

    elif page == "A/B Experiment":

        ab = pd.read_csv(
            base / "data/processed/ab_summary.csv"
        )

        weekly = pd.read_csv(
            base / "data/processed/ab_weekly_novelty.csv"
        )

        ab["metric"] = ab["metric"].str.strip()

        # Extract experiment metrics
        conversion = ab.loc[
            ab["metric"] == "Conversion Rate (%)",
            "lift_percentage"
        ].iloc[0]

        aov_lift = ab.loc[
            ab["metric"] == "Customer AOV",
            "lift_percentage"
        ].iloc[0]

        cm_lift = ab.loc[
            ab["metric"] == "Variable CM per User",
            "lift_percentage"
        ].iloc[0]

        srm = ab["srm_p_value"].iloc[0]

        # KPI cards
        k1, k2, k3, k4 = st.columns(4)

        k1.metric(
            "Conversion Lift",
            f"{conversion:.2f}%"
        )

        k2.metric(
            "AOV Lift",
            f"{aov_lift:.2f}%"
        )

        k3.metric(
            "CM Lift",
            f"{cm_lift:.2f}%"
        )

        k4.metric(
            "SRM p-value",
            f"{srm:.4f}"
        )

        st.caption(
            "Full experiment results. Date, city and "
            "daypart filters do not affect this page."
        )

        left, right = st.columns(2)

        # Weekly novelty effect
        with left:

            weekly = weekly.sort_values("week")

            fig = px.line(
                weekly,
                x="week",
                y="lift_percentage",
                markers=True,
                title="Weekly Novelty Effect",
                color_discrete_sequence=["#38BDF8"]
            )

            fig.update_traces(
                line_width=3,
                marker_size=8
            )

            fig.add_hline(
                y=0,
                line_dash="dash",
                line_color="#94A3B8"
            )

            fig.update_layout(
                xaxis_title="Experiment Week",
                yaxis_title="Relative Lift (%)"
            )

            st.plotly_chart(
                style_chart(fig, 340),
                use_container_width=True
            )

        # Relative lift comparison
        with right:

            lift_data = ab.copy()

            lift_data["Direction"] = (
                lift_data["lift_percentage"].map(
                    lambda x: "Positive"
                    if x >= 0 else "Negative"
                )
            )

            fig = px.bar(
                lift_data,
                x="lift_percentage",
                y="metric",
                orientation="h",
                color="Direction",
                text="lift_percentage",
                title="Experiment Relative Lift",
                color_discrete_map={
                    "Positive": "#38BDF8",
                    "Negative": "#F87171"
                }
            )

            fig.update_traces(
                texttemplate="%{text:.2f}%",
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(
                xaxis_title="Relative Lift (%)",
                yaxis_title="",
                showlegend=False,
                xaxis_range=[-45, 25]
            )

            st.plotly_chart(
                style_chart(fig, 340),
                use_container_width=True
            )

        # Statistical results table
        st.subheader("A/B Experiment Statistical Results")

        results = ab[[
            "metric",
            "control",
            "treatment",
            "lift_percentage",
            "p_value",
            "ci_lower",
            "ci_upper",
            "significant"
        ]].copy()

        results["control"] = (
            results["control"].round(4)
        )

        results["treatment"] = (
            results["treatment"].round(4)
        )

        results["lift_percentage"] = (
            results["lift_percentage"].map(
                lambda x: f"{x:.2f}%"
            )
        )

        results["p_value"] = (
            results["p_value"].map(
                lambda x: f"{x:.4g}"
            )
        )

        results["95% CI"] = results.apply(
            lambda row:
            f"[{row['ci_lower']:.4f}, "
            f"{row['ci_upper']:.4f}]",
            axis=1
        )

        results["significant"] = (
            results["significant"].astype(str).map(
                lambda x: "Yes"
                if x.lower() == "true" else "No"
            )
        )

        results = results.drop(
            columns=["ci_lower", "ci_upper"]
        )

        results = results.rename(columns={
            "metric": "Metric",
            "control": "Control",
            "treatment": "Free Delivery",
            "lift_percentage": "Lift %",
            "p_value": "p-value",
            "significant": "Significant"
        })

        results = results[[
            "Metric",
            "Control",
            "Free Delivery",
            "Lift %",
            "p-value",
            "95% CI",
            "Significant"
        ]]

        st.dataframe(
            results,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Confidence intervals represent absolute "
            "treatment-control differences, not relative lift."
        )

        st.markdown(
            "**Key Insight:** Free delivery significantly "
            "increased orders per user, but significantly "
            "reduced variable contribution margin per user. "
            "Conversion and AOV changes were not statistically "
            "significant at the 5% level."
        )


    # PAGE 5: A/B SEGMENT DETAILS

    elif page == "A/B Segment Details":

        city_ab = pd.read_csv(
            base / "data/processed/ab_city_summary.csv"
        )

        segment_ab = pd.read_csv(
            base / "data/processed/ab_segment_summary.csv"
        )

        # Experiment group filter
        with filters:

            group = st.radio(
                "Experiment Group",
                ["All", "Control", "Free Delivery"]
            )

        if group != "All":

            selected_group = {
                "Control": "control",
                "Free Delivery": "free_delivery"
            }[group]

            city_ab = city_ab[
                city_ab["experiment_group"] == selected_group
            ]

            segment_ab = segment_ab[
                segment_ab["experiment_group"] == selected_group
            ]

        # Display experiment group names
        group_names = {
            "control": "Control",
            "free_delivery": "Free Delivery"
        }

        city_ab = city_ab.copy()
        segment_ab = segment_ab.copy()

        city_ab["Group"] = (
            city_ab["experiment_group"].map(group_names)
        )

        segment_ab["Group"] = (
            segment_ab["experiment_group"].map(group_names)
        )

        experiment_colors = {
            "Control": "#38BDF8",
            "Free Delivery": "#A78BFA"
        }

        st.caption(
            "Full-period experiment subgroup analysis. "
            "Only the Experiment Group filter affects this page."
        )

        # Common segment chart function
        def segment_chart(data, category, metric, title):

            fig = px.bar(
                data,
                x=metric,
                y=category,
                color="Group",
                orientation="h",
                barmode="group",
                text=metric,
                title=title,
                color_discrete_map=experiment_colors,
                category_orders={
                    "Group": ["Control", "Free Delivery"]
                }
            )

            if metric == "cm_per_user":

                fig.update_traces(
                    texttemplate="₹%{text:.2f}"
                )

                x_title = "Variable CM per User (₹)"

            else:

                fig.update_traces(
                    texttemplate="%{text:.3f}"
                )

                x_title = "Orders per User"

            fig.update_traces(
                textposition="outside",
                cliponaxis=False
            )

            fig.update_layout(
                xaxis_title=x_title,
                yaxis_title="",
                legend_title="",
                legend=dict(
                    orientation="h",
                    y=1.02,
                    x=1,
                    xanchor="right",
                    yanchor="bottom"
                )
            )

            fig.update_xaxes(
                range=[0, data[metric].max() * 1.25]
            )

            return style_chart(fig, 340)

        # City-wise experiment analysis
        left, right = st.columns(2)

        with left:

            fig = segment_chart(
                city_ab,
                "city",
                "orders_per_user",
                "City-wise Orders per User"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            fig = segment_chart(
                city_ab,
                "city",
                "cm_per_user",
                "City-wise Contribution Margin per User"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        # Customer segment analysis
        left, right = st.columns(2)

        with left:

            fig = segment_chart(
                segment_ab,
                "user_segment",
                "orders_per_user",
                "Segment-wise Orders per User"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            fig = segment_chart(
                segment_ab,
                "user_segment",
                "cm_per_user",
                "Segment-wise Contribution Margin per User"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        st.markdown(
            "**Key Insight:** Free delivery increased order "
            "frequency but reduced variable contribution "
            "margin per user across all cities and "
            "customer segments."
        )

        st.caption(
            "Subgroup comparisons are descriptive. "
            "Separate subgroup significance tests "
            "have not been performed."
        )

