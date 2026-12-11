# Studcess development plan

## W0: Planning
Goal: define the MVP and plan out the expected deliverables for each week

- Review this plan
- Define MVP (minimal viable product)
- Define the MVP subjects. My proposition are commonly shared first year's bachelor's subject such as **analysis**,**linear algebra**,**intro to programming**,**intro to physics**, **probability and statistics** 
- Define supported languages (english/french etc.)
- Find a suitable local or cloud LLM model for the RAG
- Discuss legal contraints (fair use, licensing and copyright), especially for exam papers
- Plan the project milestones across the 4 week period

Done definition: The MVP has been defined and a workload outline for the next 4 weeks has been established.

## W1: Setup
Goal: setup everything to begin development

- Create github repository
- Create streamlit frontend
- Setup supabase (postgres DB, auth, object storage, vector DB)
- Get a cloud LLM API key for the RAG
- Initial deployment

Done definition: Everything setup and functional

## W2: Warmup - Python fundamentals "mini-RAG"
Goal: make a tiny RAG specialized in python fundamentals. Should be able to answer user questions, generate exercises and verify user reponses

- Ingest a small amount of varied data: official textbook chapters, exercise pages, sample exams
- Setup basic text/pdf extraction
- Clean and normalization of ingested documents step
- Setup metadata schema
- Setup a basic chunking strategy
- Select an embedding model
- Store and embed the chunks into the vector database following the 2 above strategies
- Design a search engine to retrieve the closest emebeddings
- Setup LLM prompt template (eg. you are a teacher proficient in python fundatementals etc.)
- Test the model
- Create an evaluation set to evaluate the responses

Done definition: A small python RAG specialized in one topic able to correctly answer user requests as well as evaluation metrics

## W3: Ingestion pipeline
Goal: create a working, reusable pipeline for corpus ingestion.

- Define metadata schema
- Develop pdf and text extraction
    - Find a solution for extracting diagrams and images
- Develop normalization and cleaning step
- Develop the chunking strategy (eg. question and solutions together)
- Confirm the embedding model
- Methods for vector database population
- Setup duplication checking
- Create rules for a metadata tagging strategy
- Determine a processing strategy for handling ingestion jobs (eg. queue)
- Handle deletion and reingestion of an ingested document

Done definition: A working end to end pipeline, tested and no errors

## W4: Data collection 
Goal: setup a core corpus which covers all of the initial launch subjects

- Define the data sources and maintain a register (eg. online textbooks, exercises, published past exams etc)
- Ingest theory
- Ingest exercises
- Ingest past exams
- Verify the final result

Done definition: A base corpus of 5-10 documents of mixed content per subject, expand if it is not sufficient

## W5: Retrieval and RAG core
Goal: establish a strategy for the retrieval step

- Expanded retrieval: embed query, similarity search and apply metadata filters
- Expand the LLM prompt template for all of the use cases
- Handle special cases: "out of scope", prompt injection attacks
- Continuously collect metrics

Done definition: Working RAG on the launch subjects. Evaluation metrics collected.

## W6: Advanced generation pipeline
Goal: generate large structured amounts of content beyond simple Q/A

- Initialization: a job is submitted to request one of several types of content: theory, exercises or mock exams through a tailored prompt template which first needs to get augmented with context and schemas:
    - Context: context from the relevant call, therefore RAG calls are made to retrieve crucial information to handle a request. Eg. Generate a MCQ style question on scala operators, we would need to search the course material for information about scala operators
    - Schemas: the formatting for the generation job. For example if we wish to make  MCQ style question we will need a schema: Question, 4 choices and a solution to this question
- The job is submitted in a queue, implement parrelization to handle multiple such jobs at once. For example, for a page of 10 MCQ questions it is better to generate several at once rather than 1 by 1.

## W7: Frontend integration
Goal: Build a frontend to support user interaction

- Page design, layout and navigation
- Signup and login pages
- Profile page for the user
- Study plan CRUD
    - Study plan form: Users add exam date, exam description, topics etc to help specify their study plans for the exam they are preparing
    - Users can have multiple ongoing study plans and should easily be able to switch between them
    - Users can update their ongoing study plans by modifying information
    - Users can delete their study plans
- Interactive theory format
    - Styled, easy to read and understand, correctly seperated and classified (not one big blob)
    - Can be saved into pdf format
    - Nice to have: diagrams and pictures inside the theory pages
- Exercise format
    - Interactive UI such as checkboxes for MCQs, text fields for open-ended questions
    - Direct feedback: users will be able to verify their answers and see what they got right or wrong with reasons
- Mock exam format, simulated to ressemble what the real exam could look like. Would come with an "exam mode" to simulate real exam constraints such as a timer
    - Format modelled after the user's specifications
    - Timer for completion, also taken from the user's specifications
    - Feedback post submission: grade + corrections
    - Possibility to try again, generate a new exam
- Chatbot interface, which the user can use to ask questions
- Connect frontend to backend
- Load and error states

Done definition: There is a user interface for the project

## W9: User uploads
Goal: Support user uploads to help tailor the RAG to their use

- Upload UI for user provided files
- File validation (type,size etc)
- Status states (queued, processing, ready, failed)
- CRUD for user document management

Done definition: Users are able to upload documents, such as their personal notes to their study plans.

## W10: Mock exams
Goal: Generate mock exams that are close to past exam samples provided by students, in order to closely simulate how it could look like

- Setup schema for the mock exam
- Retrieve context from past exam samples
- Make the generation prompt for past exams
- Setup LLM judge to correct the exam
- Test to make sure it works properly

Done definition: Mock exams are functional from the application

## W11: Progress dashboard
Goal: create a simple user dashboard to track how the user performs in their studies
- Accuracy per topic: evaluate how well the student performs on the practice questions for each topic
- Completion rate: track how many topics the student has covered for a particular plan

## W11: Evaluation
Goal: Evaluate different embedding and generation models to see how they perform, in order to determine which are the best fit

- Create notebook script with graphs at the end for data visualization, ideally confusion matrix and bar graph for accuracy, precision and recall
- Setup seperate database for evaluation data
- Refine evaluation pipeline
- Run the evaluation tasks:
    - Vector search and retrieval: Test the embedding models, and generation models against an evaluation set of questions for questions
    - Classification: Test the generation model to determine how well the model classifies the topic for chunks of data
    - Generation: Let an LLM be the judge against a set of criterion

## W12: Project wrapup
Goal: prepare the project for the presentation

- Plan the project demo
- Create the presentation slides
- Gather graphs for visualization of the application metrics