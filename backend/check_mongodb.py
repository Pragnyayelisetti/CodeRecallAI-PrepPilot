"""Check connectivity and required indexes without printing the connection string."""
import sys
from app.auth.accounts import mongo

def main():
    try:
        store=mongo()
        store.command("ping")
    except Exception:
        print("MongoDB unavailable. Start the MongoDB service or check MONGODB_URI and MONGODB_DB in backend/.env.")
        print("Atlas users should check the database user, network access and permission to create indexes.")
        return 1
    print("MongoDB connected. CodeRecall account indexes are ready.")
    return 0

if __name__=="__main__":
    sys.exit(main())
