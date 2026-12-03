from langchain_community.vectorstores import FAISS
import os

from app.components.embeddings import get_embedding_model

from app.common.logger import get_logger
from app.common.custom_exception import CustomException

from app.config.config import DB_FAISS_PATH

logger = get_logger(__name__)

def load_vector_store():
    try:
        embedding_model = get_embedding_model()

        candidate_paths = [
            DB_FAISS_PATH,
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "vectorstore", "db_faiss")),
            os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "vectorstore", "db_faiss")),
            "/app/vectorstore/db_faiss",
            "/app/app/vectorstore/db_faiss",
        ]

        faiss_path = next(
            (
                p for p in candidate_paths
                if os.path.exists(p)
                and os.path.exists(os.path.join(p, "index.faiss"))
                and os.path.exists(os.path.join(p, "index.pkl"))
            ),
            None,
        )

        if faiss_path:
            logger.info(f"Loading existing vectorstore from {faiss_path}...")
            return FAISS.load_local(
                faiss_path,
                embedding_model,
                allow_dangerous_deserialization=True,
            )

        logger.warning(f"Valid FAISS files not found in any candidate path: {candidate_paths}")
        return None

    except Exception as e:
        error_message = CustomException("Failed to load vectorstore", e)
        logger.error(str(error_message))
        raise error_message

#Creating new vectorstore function
def save_vector_store(text_chunks):
    try:
        if not text_chunks:
            raise CustomException("No chunks were found......")
        logger.info("Generating our new vectorstore")

        embedding_model = get_embedding_model()

        db = FAISS.from_documents(text_chunks,embedding_model)

        logger.info("Saving vectorstoree")

        db.save_local(DB_FAISS_PATH)

        logger.info("Vectorstore saved successfully.........")

        return db
    
    except Exception as e:
            error_message = CustomException("Failed to create new vectorstore" , e)
            logger.error(str(error_message))
    
    


