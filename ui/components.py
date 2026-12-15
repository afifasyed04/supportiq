import streamlit as st


def page_header(title, subtitle):

    st.title(title)
    st.caption(subtitle)
    st.divider()


def metric_card(label, value, help_text=None):

    st.metric(
        label=label,
        value=value,
        help=help_text
    )


def section_header(title, description=None):

    st.subheader(title)

    if description:
        st.caption(description)


def system_status(healthy):

    if healthy:
        st.sidebar.success("System operational")
    else:
        st.sidebar.error("Backend unavailable")