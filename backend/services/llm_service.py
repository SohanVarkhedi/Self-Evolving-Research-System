"""
EvoResearch LLM Service
Handles LLM response generation. In demo mode, returns high-quality
pre-generated responses without requiring an API key.
"""
import random
import re
from config import DEMO_MODE, OPENAI_API_KEY, LLM_MODEL

# ── Demo response templates ─────────────────────────────────

DEMO_RESPONSES = {
    "explain": {
        "machine learning": """## Machine Learning Explained

Machine Learning (ML) is a subset of artificial intelligence that enables systems to automatically learn and improve from experience without being explicitly programmed.

### Core Concepts

**Supervised Learning** trains models on labeled data — the algorithm learns a mapping from inputs to outputs. Common algorithms include:
- **Linear Regression** for continuous predictions
- **Random Forests** for classification tasks
- **Support Vector Machines** for high-dimensional data

**Unsupervised Learning** discovers hidden patterns in unlabeled data:
- **K-Means Clustering** groups similar data points
- **PCA** reduces dimensionality while preserving variance
- **Autoencoders** learn compressed representations

**Reinforcement Learning** trains agents through reward signals in an environment, powering applications from game AI to robotics.

### The ML Pipeline

1. **Data Collection** → Gather relevant, representative data
2. **Preprocessing** → Clean, normalize, handle missing values
3. **Feature Engineering** → Extract meaningful features
4. **Model Selection** → Choose appropriate algorithm
5. **Training** → Fit model to training data
6. **Evaluation** → Validate using metrics (accuracy, F1, RMSE)
7. **Deployment** → Serve predictions in production

### Key Insight
The quality of your data matters more than the sophistication of your algorithm. A simple model with excellent data will outperform a complex model with poor data.""",

        "deep learning": """## Deep Learning: Neural Networks at Scale

Deep Learning is a specialized branch of machine learning that uses artificial neural networks with multiple layers (hence "deep") to model complex patterns in data.

### Architecture Fundamentals

**Neurons & Layers**: Each neuron applies a weighted sum followed by a non-linear activation function. Layers stack to form increasingly abstract representations:
- **Input Layer** → Raw features
- **Hidden Layers** → Learned representations
- **Output Layer** → Predictions

**Key Architectures**:
| Architecture | Best For | Example |
|---|---|---|
| CNN | Images, spatial data | ResNet, VGG |
| RNN/LSTM | Sequential data | Machine translation |
| Transformer | NLP, vision, everything | GPT, BERT, ViT |
| GAN | Generation | StyleGAN, DALL-E |

### Training Deep Networks

- **Backpropagation** computes gradients through the chain rule
- **Optimizers** (Adam, SGD) update weights to minimize loss
- **Regularization** (Dropout, BatchNorm) prevents overfitting
- **Learning Rate Scheduling** adapts training dynamics

### Modern Breakthroughs
The Transformer architecture (2017) revolutionized deep learning by introducing self-attention mechanisms, enabling parallel processing and capturing long-range dependencies. This led to GPT, BERT, and the current era of Large Language Models.""",

        "natural language processing": """## Natural Language Processing (NLP)

NLP is the field of AI concerned with giving computers the ability to understand, interpret, and generate human language.

### Core NLP Tasks

1. **Tokenization** — Splitting text into meaningful units (words, subwords)
2. **Named Entity Recognition (NER)** — Identifying entities (people, places, organizations)
3. **Sentiment Analysis** — Determining emotional tone
4. **Text Classification** — Categorizing documents
5. **Machine Translation** — Converting between languages
6. **Question Answering** — Extracting answers from context

### Evolution of NLP

**Traditional (pre-2018)**: TF-IDF, Word2Vec, LSTMs
**Transformer Era (2018+)**: BERT, GPT, T5
**LLM Era (2022+)**: ChatGPT, Claude, Gemini — few-shot learning, instruction following

### Key Technologies
- **Word Embeddings**: Dense vector representations (Word2Vec, GloVe, FastText)
- **Attention Mechanism**: Allows models to focus on relevant parts of input
- **Transfer Learning**: Pre-train on large corpora, fine-tune on specific tasks
- **Prompt Engineering**: Designing inputs to elicit desired outputs from LLMs""",

        "default": """## Overview

This is a fundamental concept in modern computing and artificial intelligence.

### Key Points

1. **Foundation**: Built on decades of research in mathematics, statistics, and computer science
2. **Applications**: Widely used across industries from healthcare to finance
3. **Core Principle**: Learning patterns from data to make predictions or decisions
4. **Best Practices**: Start with simple approaches, validate rigorously, iterate based on results

### Getting Started

To dive deeper into this topic, consider:
- Understanding the mathematical foundations (linear algebra, probability)
- Hands-on practice with real datasets
- Reading seminal papers in the field
- Building projects to solidify understanding

### Resources
- Academic papers on arXiv
- Online courses (Coursera, fast.ai)
- Open-source implementations on GitHub
- Community forums and discussions"""
    },

    "summarize": {
        "default": """### Summary

**Key Takeaways:**
- This field combines theoretical foundations with practical applications
- Recent advances have dramatically improved capabilities
- Understanding core principles is essential before diving into advanced topics
- The ecosystem is rapidly evolving with new tools and frameworks

**Main Components:**
1. Data processing and preparation
2. Model architecture and design
3. Training and optimization
4. Evaluation and deployment

**Current Trends:** Increased focus on efficiency, interpretability, and responsible development practices."""
    },

    "code": {
        "default": """### Implementation Example

```python
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

class SimpleModel:
    \"\"\"A clean, production-ready model implementation.\"\"\"

    def __init__(self, learning_rate=0.01, epochs=100):
        self.lr = learning_rate
        self.epochs = epochs
        self.weights = None
        self.bias = None

    def fit(self, X, y):
        n_samples, n_features = X.shape
        self.weights = np.zeros(n_features)
        self.bias = 0

        for _ in range(self.epochs):
            predictions = np.dot(X, self.weights) + self.bias
            errors = predictions - y

            # Gradient descent
            self.weights -= self.lr * (1/n_samples) * np.dot(X.T, errors)
            self.bias -= self.lr * (1/n_samples) * np.sum(errors)

        return self

    def predict(self, X):
        return np.dot(X, self.weights) + self.bias

    def score(self, X, y):
        predictions = self.predict(X)
        return 1 - np.mean((predictions - y) ** 2) / np.var(y)

# Usage
# model = SimpleModel(learning_rate=0.01, epochs=200)
# model.fit(X_train, y_train)
# print(f"R² Score: {model.score(X_test, y_test):.4f}")
```

**Key Design Decisions:**
- Clean class interface following scikit-learn conventions
- Vectorized operations with NumPy for performance
- Gradient descent with configurable hyperparameters"""
    },

    "structured": {
        "default": """### Structured Comparison

| Aspect | Traditional Approach | Modern Approach |
|--------|---------------------|-----------------|
| **Data Requirements** | Small datasets | Large datasets |
| **Feature Engineering** | Manual | Automated |
| **Interpretability** | High | Variable |
| **Computational Cost** | Low | High |
| **Performance** | Good for simple tasks | State-of-the-art |
| **Deployment** | Straightforward | Complex infrastructure |

### Pros and Cons

**Traditional Methods:**
✅ Interpretable and explainable
✅ Work well with small data
✅ Computationally efficient
❌ Limited by manual feature engineering
❌ Struggle with complex patterns

**Modern Methods:**
✅ Handle complex, high-dimensional data
✅ Automatic feature learning
✅ State-of-the-art performance
❌ Require large datasets
❌ Computationally expensive
❌ Often act as "black boxes\""""
    }
}


def generate_response(
    query: str,
    intent: str,
    topics: list[str],
    context_docs: list[dict],
    user_level: str = "intermediate",
    prompt_template: str = "",
) -> dict:
    """
    Generate an LLM response.
    In demo mode: returns pre-built high-quality responses.
    In live mode: calls OpenAI API.

    Returns: {answer: str, tokens_used: int}
    """
    if DEMO_MODE or not OPENAI_API_KEY:
        return _demo_generate(query, intent, topics, context_docs, user_level)

    return _api_generate(query, intent, topics, context_docs, user_level, prompt_template)


def _demo_generate(
    query: str, intent: str, topics: list[str],
    context_docs: list[dict], user_level: str
) -> dict:
    """Generate a response using pre-built templates."""
    intent_responses = DEMO_RESPONSES.get(intent, DEMO_RESPONSES["explain"])

    # Try to match a specific topic
    answer = None
    for topic in topics:
        topic_key = topic.lower()
        if topic_key in intent_responses:
            answer = intent_responses[topic_key]
            break

    if not answer:
        answer = intent_responses.get("default", DEMO_RESPONSES["explain"]["default"])

    # Personalize based on user level
    if user_level == "beginner":
        answer = f"*Simplified for beginners:*\n\n{answer}"
    elif user_level == "advanced":
        answer = f"*Advanced deep-dive:*\n\n{answer}"

    # Append context if docs found
    if context_docs:
        sources_text = "\n\n---\n**Sources consulted:**\n"
        for doc in context_docs[:3]:
            sources_text += f"- {doc.get('title', 'Unknown')}\n"
        answer += sources_text

    return {
        "answer": answer,
        "tokens_used": len(answer.split()) * 2,  # rough estimate
    }


def _api_generate(
    query: str, intent: str, topics: list[str],
    context_docs: list[dict], user_level: str,
    prompt_template: str = ""
) -> dict:
    """Generate response via OpenAI API."""
    try:
        import openai
        client = openai.OpenAI(api_key=OPENAI_API_KEY)

        # Build context from retrieved docs
        context = ""
        if context_docs:
            context = "Relevant context:\n"
            for doc in context_docs:
                context += f"- {doc.get('title', '')}: {doc.get('snippet', '')}\n"

        system_prompt = prompt_template or f"""You are an expert research assistant.
User level: {user_level}
Intent: {intent}
Topics: {', '.join(topics)}

Provide a thorough, well-structured response. Use markdown formatting.
If the user is a beginner, use simpler language and more examples.
If advanced, go deeper into technical details.

{context}"""

        response = client.chat.completions.create(
            model=LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query},
            ],
            temperature=0.7,
            max_tokens=2000,
        )

        return {
            "answer": response.choices[0].message.content,
            "tokens_used": response.usage.total_tokens if response.usage else 0,
        }
    except Exception as e:
        # Fallback to demo mode on error
        return _demo_generate(query, intent, topics, context_docs, user_level)
