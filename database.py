

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

engine = create_engine(
     "sqlite+libsql:///embedded.db",
     connect_args={
         "sync_url": "libsql://coll-a362005111cd44f796e14164a7a4bb83-mayson.aws-ap-south-1.turso.io",
         "auth_token": "eyJhbGciOiJFZERTQSIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODA5MTIzNTEsInAiOnsicm9hIjp7Im5zIjpbIjAxOWVhNmE1LWUxMDEtN2VkNC05OGFlLTViMjc2ZTliMTllOCJdfSwicnciOnsibnMiOlsiMDE5ZWE2YTUtZTEwMS03ZWQ0LTk4YWUtNWIyNzZlOWIxOWU4Il19fSwicmlkIjoiZjZkZDJjODktNDdmMy00NzRmLWJiMDktN2RhMGEwMzhjMzdmIn0.iS-nTbn3ssWZ9Tf1AdZXIlJ1nqc0uk0TM4lBvna6HSbIjVpcRKc5rDH9wU7DjDjJ1GEiyRfLJUn8u-62mQZeAA",
     },
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, expire_on_commit=False)
Base = declarative_base()

