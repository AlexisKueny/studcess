# Week 1
Implemented features:
- Setup the vector database inside supabase, and make sure connections work
- Initial RAG pipeline:
    - Multi document support: the RAG supports material from various themes differing in course, course type and language. The mentionned fields serve as hard filters to assist retrieval.
    - Document processing: document processing is handled by Docling, to normalize input documents into pdf format. This allows the detection of notable features such as headings to perform smart chunking
    - Hyperparameters: embedding model, K for KNN and the generation model govern the accuracy of the model
    - Chunking: a chunking system in place to store chunks for embedding in the vector DB
    - Vector embedding and retrieval: chunks are embedded and questions can be asked through a basic notebook interface
- Any kind of question can be passed to the RAG through a prompt template. Through the template, the prompt is augmented with retrieved context.
- Beginnings of the frontend: a small streamlit app containing a chatbot interface
- Evaluation notebook to test generation/embedding model pairs

Planned for next week:
- Port the notebook code into python files to lay the app groundwork
- Implement the generation pipeline for complex requests: MCQ, mock exam etc.
- Augment the data: more documents, courses and possibly more fields
- Expand the evaluation set
- Handle user accounts and preferences

Encountered difficulties:
- Document processing with docling takes a lot of time, CUDA parrelization could help
- Rag innacuracies: fails to answer question on a topic, but answers correctly when reframed. Needs fine tuning

# Week 2
Implemented features:
- Proper RAG backend
- LLM assisted classification system of chunk headers into topics: this was a necessary step in order to properly render generated content in created study plans. How it works is that it basically groups chunks by their headings, for example (8. Structures de données 1 Les tableaux) and ask an LLM to classify as the most likely topics. I also pass it a memory of previously classified topics so that it can be classified as one of them if the relationship is close enough. 2 benefits: I get to properly differentiate chunks inside a document by their respective topics, and we get to filter noise (for example admin slides etc.)
- Generation of exercises and theory by topic: a generation pipeline which consists of a constructed prompt to an LLM generation model with 2 crucial components: a block of context retrieved from the DB by filtering chunks by topic thanks to the previous classification system, and a schema to properly format the results. For example, i defined that an MCQ question must always have 1 question, 1 solution, 4 options with 1 correct option, and 1 explanation.
- Development of the frontend: development of the frontend to facilitate user experience with menus and interfaces for viewing theory and solving the exercises. Integration with the database to persist user actions such as study plan creation and generated content. Also basic integration of authentication with supabase auth to make way for management of multiple user accounts.
- Ingestion of the imperative programming cours: successful ingestion of the entire imperative programming dataset which is fully accessible inside the application.

Planned for next week:
- Ingestion of more diverse course material: To see and optimize how the application responds to the introduction of more subjects (e.g. calculus etc.)
- Development of the evaluation: Development of the evaluation to collect metrics on the models used for classifying topics, and look for ways to properly evaluate content generation.
- Generation of mock exams: Generation of a mock exam at the end of the study plan to simulate how a real exam, and its conditions would look like.

Continuous work:
- Fine tuning: Fine tuning of prompts and context retrieval to improve generation results.
- Pipeline oprimization: Optimizing the pipeline to improve latency and output quality

# Week 3
Implemented features:
- Total ingestion of 3 courses: Imperative programming, Analyse 1 and Computer architecture
- MVP full stack application with a user interface connected to the RAG backend. Persistance by expanding the postgres database.
- Mock exam generation: generation of mock exam designed to model past exams loaded into the application.
- Small dashboard for user performance tracking across the study plan.
- Evaluation of models: development of an evaluation pipeline to evaluate the performance of different models inside the application. Implemented data visualization to collect meaningul graphs for the report.
- General project maintenance, code cleaning and optimization to make sure the project is in a deliverable state.

