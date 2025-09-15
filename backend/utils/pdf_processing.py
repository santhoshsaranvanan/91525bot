from PyPDF2 import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter

# Function to read PDF text
def get_pdf_text(pdf_files):
    text = ""
    for pdf in pdf_files:
        reader = PdfReader(pdf)
        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content
    return text

# Function to split text into character-based chunks
def get_character_chunks(text, chunk_size=1000, chunk_overlap=100):
    # Initialize RecursiveCharacterTextSplitter
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,         # Number of characters per chunk
        chunk_overlap=chunk_overlap    # Number of overlapping characters
    )
    
    # Split text into chunks
    chunks = text_splitter.split_text(text)
    return chunks

# Example usage
# text = """
# Artificial Intelligence (AI) is a branch of computer science that aims to create machines capable of intelligent behavior. AI systems can perform tasks that normally require human intelligence, such as understanding natural language, recognizing patterns, solving problems, and making decisions. The field of AI has grown rapidly over the past decade due to advances in computing power, big data, and sophisticated algorithms. Machine Learning (ML) is a subset of AI that focuses on the development of algorithms that allow computers to learn from and make predictions or decisions based on data. ML techniques include supervised learning, unsupervised learning, and reinforcement learning. These techniques are widely used in various applications, from recommendation systems to autonomous vehicles.
# Natural Language Processing (NLP) is another key area of AI that deals with the interaction between computers and human languages. NLP enables machines to read, understand, and generate human language. Applications of NLP include chatbots, translation services, sentiment analysis, and information extraction from large volumes of text.
# Computer Vision is an AI field that enables machines to interpret and process visual information from the world, such as images or videos. Computer vision techniques are applied in areas such as facial recognition, medical imaging analysis, and autonomous driving systems. The integration of computer vision with other AI techniques has expanded the possibilities of automation in industries.
# The ethical implications of AI are also an important consideration. As AI systems become more advanced, questions about privacy, bias, accountability, and job displacement have emerged. It is crucial to develop AI responsibly, ensuring fairness, transparency, and safety in all applications.
# Finally, the future of AI looks promising, with ongoing research in areas such as explainable AI, quantum computing for AI, and human-AI collaboration. Organizations across the globe are investing heavily in AI research and deployment to drive innovation, efficiency, and societal benefits.
# """

# chunks = get_character_chunks(text)

# # Output chunks
# for i, chunk in enumerate(chunks):
#     print(f"--- Chunk {i+1} ---\n{chunk}\n")
