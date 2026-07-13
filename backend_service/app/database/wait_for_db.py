import os
import time
import sqlalchemy


def wait_for_db(url, timeout=60):
    start = time.time()
    while True:
        try:
            engine = sqlalchemy.create_engine(url)
            conn = engine.connect()
            conn.close()
            print('Database available')
            return True
        except Exception as e:
            if time.time() - start > timeout:
                print('Timed out waiting for database')
                raise
            print('Waiting for database...')
            time.sleep(2)


if __name__ == '__main__':
    DATABASE_URL = os.getenv('DATABASE_URL', 'postgresql+psycopg2://postgres:postgres@db:5432/releases')
    wait_for_db(DATABASE_URL)
