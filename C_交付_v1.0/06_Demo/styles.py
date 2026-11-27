# -*- coding: utf-8 -*-
"""Streamlit 页面样式。"""
import streamlit as st


def inject_css() -> None:
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .block-container {max-width: 1050px; padding-top: 1.4rem;}

        .hero {
            background: linear-gradient(135deg, #e8f5e9 0%, #e3f2fd 100%);
            padding: 22px 26px;
            border-radius: 18px;
            margin-bottom: 18px;
            border: 1px solid #d7e8e0;
        }
        .hero h1 {margin: 0; font-size: 30px; color: #1b3a2f;}
        .hero p {margin: 7px 0 0; color: #47645a; font-size: 14px;}

        .empty {
            text-align: center;
            color: #6b7f83;
            padding: 42px 0 30px;
            font-size: 16px;
            line-height: 1.9;
        }

        div[data-testid="stChatMessage"] {
            max-width: 780px;
            border-radius: 14px;
        }
        div[data-testid="stChatMessage"] p {
            font-size: 15px;
            line-height: 1.75;
        }

        .stButton > button {
            border-radius: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
