# Science center recovery sandbox. Render sets PORT (10000); locally it falls back to 8501.
FROM python:3.11-slim

RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    PYTHONUNBUFFERED=1
WORKDIR $HOME/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

COPY --chown=user app ./app
COPY --chown=user results ./results
COPY --chown=user .streamlit ./.streamlit

EXPOSE 8501
# exec: Streamlit itself gets the stop signal when Render restarts the service
CMD ["sh", "-c", "exec streamlit run app/Home.py --server.port=${PORT:-8501} --server.address=0.0.0.0"]
