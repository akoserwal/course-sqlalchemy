"""
Exercise 2: Connection Pooling and Sizing

Goals:
- Observe pool size, overflow, and checkout behavior
- Measure time improvements with pooling
"""

import time
from sqlalchemy import create_engine, text


def run_pooling_demo():
    # Small pool to visualize behavior
    engine = create_engine(
        "sqlite:///:memory:", echo=False, pool_size=2, max_overflow=1
    )

    # Warm-up
    with engine.begin() as conn:
        conn.execute(text("select 1"))

    start = time.time()
    for _ in range(50):
        with engine.begin() as conn:
            conn.execute(text("select 1"))
    no_pool_time = time.time() - start

    print(f"Completed 50 short transactions in {no_pool_time:.4f}s (pooled)")


if __name__ == "__main__":
    run_pooling_demo()
