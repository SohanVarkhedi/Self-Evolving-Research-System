"""
EvoResearch Seed Data
Pre-populates the database with sample research articles and a demo user.
"""
import uuid
from datetime import datetime, timezone, timedelta
import random

from database import SessionLocal, User, Interaction, Content, TopicGraphEdge, init_db
from auth import hash_password


def get_sample_documents() -> list[dict]:
    """Return a collection of sample research documents for the FAISS index."""
    return [
        {
            "id": "doc-01",
            "title": "Introduction to Machine Learning",
            "body": "Machine learning is a branch of artificial intelligence that focuses on building systems that learn from data. Instead of being explicitly programmed, these systems identify patterns and make decisions with minimal human intervention. Key approaches include supervised learning, unsupervised learning, and reinforcement learning. Supervised learning uses labeled training data, while unsupervised learning discovers hidden patterns. The field has grown enormously with applications in healthcare, finance, autonomous vehicles, and natural language processing.",
            "source": "ML Fundamentals Textbook",
            "content_type": "article",
            "topics": ["machine learning", "data science"],
        },
        {
            "id": "doc-02",
            "title": "Deep Learning and Neural Networks",
            "body": "Deep learning uses artificial neural networks with multiple layers to model complex patterns in data. Convolutional Neural Networks (CNNs) excel at image recognition, while Recurrent Neural Networks (RNNs) and LSTMs handle sequential data. The Transformer architecture, introduced in 2017, revolutionized the field with self-attention mechanisms. Modern deep learning frameworks like PyTorch and TensorFlow make it accessible to implement these architectures. Training deep networks requires large datasets, powerful GPUs, and careful hyperparameter tuning.",
            "source": "Deep Learning Research Journal",
            "content_type": "article",
            "topics": ["deep learning", "machine learning"],
        },
        {
            "id": "doc-03",
            "title": "Natural Language Processing with Transformers",
            "body": "NLP has been transformed by the advent of Transformer models. BERT (Bidirectional Encoder Representations from Transformers) introduced pre-training for NLP tasks, achieving state-of-the-art results on benchmarks. GPT models demonstrated that large language models could perform few-shot learning. Modern NLP pipelines include tokenization, embedding, attention-based encoding, and task-specific heads. Applications span sentiment analysis, machine translation, question answering, and text generation.",
            "source": "NLP Conference Proceedings",
            "content_type": "article",
            "topics": ["natural language processing", "deep learning"],
        },
        {
            "id": "doc-04",
            "title": "Computer Vision: From CNNs to Vision Transformers",
            "body": "Computer vision has evolved from hand-crafted features (SIFT, HOG) to deep learning approaches. CNNs like ResNet and EfficientNet set new benchmarks in image classification. Object detection models (YOLO, Faster R-CNN) enable real-time detection. Recently, Vision Transformers (ViT) have shown that attention mechanisms can match or exceed CNNs for image understanding. The field now encompasses image segmentation, generation, 3D reconstruction, and video understanding.",
            "source": "Computer Vision Annual Review",
            "content_type": "article",
            "topics": ["computer vision", "deep learning"],
        },
        {
            "id": "doc-05",
            "title": "Reinforcement Learning: Principles and Applications",
            "body": "Reinforcement learning (RL) trains agents to make sequential decisions by maximizing cumulative reward. Key concepts include states, actions, policies, and value functions. Q-learning and Deep Q-Networks (DQN) combine RL with neural networks. Policy gradient methods like PPO and A3C are used for continuous action spaces. RL has achieved superhuman performance in games (AlphaGo, Atari) and is being applied to robotics, recommendation systems, and autonomous driving.",
            "source": "RL Research Handbook",
            "content_type": "article",
            "topics": ["reinforcement learning", "machine learning"],
        },
        {
            "id": "doc-06",
            "title": "Generative AI: LLMs, Diffusion Models, and Beyond",
            "body": "Generative AI creates new content — text, images, audio, video. Large Language Models (LLMs) like GPT-4 and Claude generate human-quality text. Diffusion models (Stable Diffusion, DALL-E) create photorealistic images from text prompts. Key techniques include autoregressive generation, denoising diffusion, and variational autoencoders. Prompt engineering, RLHF (Reinforcement Learning from Human Feedback), and fine-tuning enable customization. Challenges include hallucination, bias, and the environmental cost of training.",
            "source": "Generative AI Survey 2025",
            "content_type": "article",
            "topics": ["generative ai", "deep learning"],
        },
        {
            "id": "doc-07",
            "title": "Data Science: Tools, Techniques, and Best Practices",
            "body": "Data science combines statistics, programming, and domain expertise to extract insights from data. The Python ecosystem (pandas, NumPy, scikit-learn, matplotlib) is the standard toolkit. Key steps include data collection, cleaning, exploratory data analysis, feature engineering, modeling, and communication of results. Statistical methods like hypothesis testing, regression analysis, and Bayesian inference form the foundation. Modern data science also leverages big data tools like Spark and cloud platforms.",
            "source": "Data Science Practitioner Guide",
            "content_type": "article",
            "topics": ["data science", "python", "mathematics"],
        },
        {
            "id": "doc-08",
            "title": "Python for Scientific Computing",
            "body": "Python has become the lingua franca of scientific computing and AI. NumPy provides efficient array operations, pandas handles tabular data, and matplotlib/seaborn enable visualization. For machine learning, scikit-learn offers classical algorithms, while PyTorch and TensorFlow power deep learning. Jupyter notebooks facilitate exploratory analysis. Advanced features like decorators, generators, type hints, and async/await make Python both powerful and readable. Package management with pip and virtual environments ensures reproducibility.",
            "source": "Python Documentation",
            "content_type": "article",
            "topics": ["python", "data science"],
        },
        {
            "id": "doc-09",
            "title": "Mathematics for Machine Learning",
            "body": "Machine learning rests on mathematical foundations. Linear algebra (vectors, matrices, eigendecomposition) underpins neural networks. Calculus (gradients, chain rule) drives optimization through backpropagation. Probability and statistics (Bayes theorem, distributions, hypothesis testing) enable reasoning under uncertainty. Optimization theory (convex optimization, gradient descent, Adam optimizer) guides training. Understanding these fundamentals is crucial for designing new architectures and debugging existing ones.",
            "source": "Mathematics for ML Textbook",
            "content_type": "article",
            "topics": ["mathematics", "machine learning"],
        },
        {
            "id": "doc-10",
            "title": "Database Systems and Query Optimization",
            "body": "Modern database systems range from relational (PostgreSQL, MySQL) to NoSQL (MongoDB, Cassandra) to vector databases (Pinecone, Weaviate). SQL remains essential for structured data querying. Query optimization involves indexing strategies, query planning, and understanding execution plans. For AI applications, vector databases enable similarity search over embeddings. Redis provides high-speed caching. Database design principles include normalization, denormalization for read performance, and ACID vs BASE consistency models.",
            "source": "Database Systems Course",
            "content_type": "article",
            "topics": ["databases", "data science"],
        },
        {
            "id": "doc-11",
            "title": "Cloud Computing for AI Workloads",
            "body": "Cloud platforms (AWS, Azure, GCP) provide scalable infrastructure for AI. Key services include GPU instances for training, managed ML platforms (SageMaker, Vertex AI), and serverless computing for inference. Kubernetes orchestrates containerized workloads. Docker ensures environment consistency. CI/CD pipelines automate deployment. Cost optimization involves spot instances, auto-scaling, and model compression. MLOps practices ensure reproducibility, monitoring, and governance of deployed models.",
            "source": "Cloud Architecture Guide",
            "content_type": "article",
            "topics": ["cloud computing", "machine learning"],
        },
        {
            "id": "doc-12",
            "title": "Ethics in AI: Bias, Fairness, and Responsibility",
            "body": "AI ethics addresses the societal impact of AI systems. Bias can enter through training data, algorithm design, or deployment context. Fairness metrics (demographic parity, equalized odds) quantify disparate impact. Explainability techniques (SHAP, LIME, attention visualization) make model decisions interpretable. Responsible AI frameworks include impact assessments, human oversight, transparency, and accountability. Regulations like the EU AI Act are shaping governance requirements for high-risk AI applications.",
            "source": "AI Ethics Foundation",
            "content_type": "article",
            "topics": ["ethics in ai", "machine learning"],
        },
        {
            "id": "doc-13",
            "title": "Robotics and Autonomous Systems",
            "body": "Robotics combines mechanical engineering, control theory, and AI. Modern robots use sensor fusion (LiDAR, cameras, IMUs) for perception. Motion planning algorithms (RRT, A*) enable navigation. ROS (Robot Operating System) provides the software framework. Deep reinforcement learning enables robots to learn complex manipulation tasks. Autonomous vehicles combine computer vision, sensor fusion, and decision-making under uncertainty. Challenges include real-time processing, safety guarantees, and human-robot interaction.",
            "source": "Robotics Research Lab",
            "content_type": "article",
            "topics": ["robotics", "reinforcement learning", "computer vision"],
        },
        {
            "id": "doc-14",
            "title": "Web Development with Modern Frameworks",
            "body": "Modern web development uses component-based frameworks (React, Vue, Svelte) for frontend and API frameworks (FastAPI, Express, Django) for backend. RESTful and GraphQL APIs connect them. State management (Redux, Zustand) handles complex UI state. CSS frameworks (Tailwind, styled-components) accelerate styling. Build tools (Vite, webpack) optimize bundles. Testing frameworks (Jest, Playwright) ensure quality. Deployment platforms (Vercel, AWS Amplify) provide seamless CI/CD. Progressive Web Apps (PWAs) enable offline functionality.",
            "source": "Web Dev Handbook",
            "content_type": "article",
            "topics": ["web development", "python"],
        },
        {
            "id": "doc-15",
            "title": "Retrieval-Augmented Generation (RAG) Systems",
            "body": "RAG combines retrieval and generation for more accurate AI responses. The pipeline: (1) embed documents into vectors, (2) store in a vector database, (3) at query time, retrieve top-k relevant chunks, (4) inject context into the LLM prompt, (5) generate a grounded response. Advanced RAG includes re-ranking, hybrid search (vector + keyword), query decomposition, and iterative retrieval. Evaluation metrics include faithfulness, answer relevance, and context precision. Production RAG requires careful chunking strategies, metadata filtering, and caching.",
            "source": "RAG Engineering Blog",
            "content_type": "article",
            "topics": ["generative ai", "natural language processing", "databases"],
        },
        {
            "id": "doc-16",
            "title": "Feature Engineering and Selection",
            "body": "Feature engineering transforms raw data into informative features for ML models. Techniques include one-hot encoding, binning, polynomial features, and text vectorization (TF-IDF, embeddings). Feature selection methods include filter methods (correlation, mutual information), wrapper methods (recursive feature elimination), and embedded methods (L1 regularization, tree importance). Automated feature engineering tools (Featuretools, AutoFeat) can discover interactions. Good features often matter more than model complexity.",
            "source": "Applied ML Course",
            "content_type": "article",
            "topics": ["machine learning", "data science"],
        },
        {
            "id": "doc-17",
            "title": "Attention Mechanisms and Self-Attention",
            "body": "Attention mechanisms allow neural networks to focus on relevant parts of the input. Self-attention computes attention scores between all pairs of positions in a sequence, enabling parallel processing and capturing long-range dependencies. Multi-head attention uses multiple attention heads to capture different types of relationships. The Transformer architecture stacks self-attention layers with feed-forward networks. Variants include cross-attention (for encoder-decoder models), sparse attention (for efficiency), and flash attention (for memory optimization).",
            "source": "Neural Architecture Deep Dive",
            "content_type": "article",
            "topics": ["deep learning", "natural language processing"],
        },
        {
            "id": "doc-18",
            "title": "Transfer Learning and Fine-Tuning",
            "body": "Transfer learning leverages pre-trained models for new tasks. In NLP, models like BERT and GPT are pre-trained on massive corpora and fine-tuned on specific tasks. In computer vision, ImageNet-pretrained models serve as feature extractors. Parameter-efficient fine-tuning methods (LoRA, adapters, prefix tuning) reduce computational costs. The key insight is that lower layers learn general features while upper layers capture task-specific patterns. Zero-shot and few-shot learning extend this to scenarios with minimal labeled data.",
            "source": "Transfer Learning Survey",
            "content_type": "article",
            "topics": ["deep learning", "machine learning"],
        },
        {
            "id": "doc-19",
            "title": "Model Evaluation and Validation",
            "body": "Proper model evaluation prevents overfitting and ensures generalization. Cross-validation (k-fold, stratified) provides robust performance estimates. Metrics vary by task: accuracy, precision, recall, F1 (classification); RMSE, MAE, R² (regression); BLEU, ROUGE (text generation). Confusion matrices visualize errors. Learning curves diagnose underfitting vs overfitting. A/B testing validates models in production. Statistical significance tests (paired t-test, McNemar's test) compare models. Calibration ensures predicted probabilities reflect true likelihood.",
            "source": "ML Best Practices Guide",
            "content_type": "article",
            "topics": ["machine learning", "data science", "mathematics"],
        },
        {
            "id": "doc-20",
            "title": "Prompt Engineering for Large Language Models",
            "body": "Prompt engineering designs input text to elicit desired LLM behavior. Techniques include zero-shot prompting (direct instruction), few-shot prompting (providing examples), chain-of-thought (step-by-step reasoning), and role prompting (assigning personas). System prompts set context and constraints. Template-based approaches enable systematic generation. Advanced methods include retrieval-augmented prompting, self-consistency (multiple reasoning paths), and tree-of-thought. Prompt optimization tools automate the search for effective prompts.",
            "source": "LLM Engineering Guide",
            "content_type": "article",
            "topics": ["generative ai", "natural language processing"],
        },
    ]


def seed_if_empty():
    """Seed the database if no users exist."""
    db = SessionLocal()
    try:
        user_count = db.query(User).count()
        if user_count > 0:
            return

        print("  [>] Seeding database...")

        # Create demo user
        demo_user = User(
            id="demo-user-001",
            username="demo",
            password_hash=hash_password("demo"),
            user_level="intermediate",
            preferences={"format": "detailed", "theme": "dark"},
            topic_weights={
                "machine learning": 0.8,
                "deep learning": 0.7,
                "natural language processing": 0.6,
                "python": 0.5,
                "data science": 0.4,
            },
        )
        db.add(demo_user)

        # Seed content
        for doc in get_sample_documents():
            content = Content(
                id=doc["id"],
                title=doc["title"],
                body=doc["body"],
                source=doc["source"],
                content_type=doc["content_type"],
                topics=doc.get("topics", []),
                quality_score=0.5 + random.random() * 0.4,
            )
            db.add(content)

        # Seed sample interactions
        sample_queries = [
            ("What is machine learning?", "explain", "machine learning", 120.0, 0.7),
            ("Explain deep learning architectures", "explain", "deep learning", 180.0, 0.85),
            ("How do transformers work in NLP?", "explain", "natural language processing", 200.0, 0.9),
            ("Write a Python function for gradient descent", "code", "python", 90.0, 0.6),
            ("Compare CNNs and Vision Transformers", "structured", "computer vision", 150.0, 0.75),
            ("Summarize reinforcement learning", "summarize", "reinforcement learning", 60.0, 0.5),
            ("What is RAG?", "explain", "generative ai", 100.0, 0.65),
            ("Explain backpropagation step by step", "explain", "deep learning", 250.0, 0.95),
            ("List data science tools", "structured", "data science", 45.0, 0.4),
            ("How does GPT work?", "explain", "generative ai", 160.0, 0.8),
        ]

        now = datetime.now(timezone.utc)
        for i, (query, intent, topic, time_spent, engagement) in enumerate(sample_queries):
            inter = Interaction(
                user_id=demo_user.id,
                query=query,
                query_intent=intent,
                response_summary=f"Response about {topic}",
                time_spent=time_spent,
                scroll_depth=0.3 + random.random() * 0.6,
                engagement_score=engagement,
                session_id="seed-session-001",
                timestamp=now - timedelta(days=13 - i, hours=random.randint(8, 20)),
            )
            db.add(inter)

        # Seed topic graph edges
        edges = [
            ("machine learning", "deep learning", 3.0),
            ("deep learning", "natural language processing", 2.0),
            ("deep learning", "computer vision", 1.0),
            ("natural language processing", "generative ai", 2.0),
            ("machine learning", "data science", 1.5),
            ("python", "machine learning", 1.0),
            ("data science", "python", 1.5),
            ("generative ai", "deep learning", 1.0),
            ("mathematics", "machine learning", 2.0),
        ]

        for src, tgt, weight in edges:
            edge = TopicGraphEdge(
                source_topic=src,
                target_topic=tgt,
                user_id=demo_user.id,
                weight=weight,
            )
            db.add(edge)

        db.commit()
        print(f"  [OK] Seeded: 1 user, {len(get_sample_documents())} documents, {len(sample_queries)} interactions")

    finally:
        db.close()
