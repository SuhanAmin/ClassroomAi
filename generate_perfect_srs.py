# -*- coding: utf-8 -*-
"""
Full regeneration script for AdhyayanShiksha_SRS.docx
"""

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
import shutil
import os

TEMPLATE_PATH = r"C:\Users\User\Documents\AdhyayanShiksha_SRS.docx"
BACKUP_PATH = r"C:\Users\User\Documents\AdhyayanShiksha_SRS_backup.docx"

if not os.path.exists(BACKUP_PATH):
    shutil.copy2(TEMPLATE_PATH, BACKUP_PATH)
    print("Backup created at:", BACKUP_PATH)

doc = docx.Document(TEMPLATE_PATH)

# Extract original table data
original_table = doc.tables[0]
table_data = []
for row in original_table.rows:
    row_vals = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
    table_data.append(row_vals)

# Adjust row 2 to eliminate "User authentication module" mention
table_data[2][1] = "User and role management architecture setup with role-based JWT logic and registration UI development"

# Clear all paragraphs and tables from document body
for p in list(doc.paragraphs):
    p._p.getparent().remove(p._p)

for t in list(doc.tables):
    t._element.getparent().remove(t._element)

def add_title(text, size_pt=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(12)):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_after = space_after
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.font.bold = True
    return p

def add_heading(text, size_pt=12, space_after=Pt(6), space_before=Pt(12)):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = space_before
    p.paragraph_format.space_after = space_after
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.font.bold = True
    return p

def add_subheading(text, size_pt=12, space_after=Pt(4), space_before=Pt(8)):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = space_before
    p.paragraph_format.space_after = space_after
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    run.font.bold = True
    run.font.italic = True
    return p

def add_para(text, space_after=Pt(8), bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = space_after
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
        
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(12)
    return p

# ----------------- CHAPTER HEADERS -----------------
add_title("CHAPTER 3", size_pt=16, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(8))
add_title("SOFTWARE REQUIREMENTS SPECIFICATION", size_pt=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=Pt(16))

# ----------------- 3.1 INTRODUCTION -----------------
add_heading("3.1 INTRODUCTION")

add_para(
    "In a traditional classroom setting, students attend lectures, take handwritten notes, and rely on their own memory to retain what was taught. When a student misses a class or fails to grasp a concept during the lecture, there is often no reliable way to revisit the exact explanation provided by the lecturer. Existing solutions such as recorded video lectures are passive and do not allow students to ask follow-up questions or receive personalized clarification."
)

add_para(
    "The proposed system, AdhyayanShiksha, is an AI-powered lecture intelligence platform designed to address these limitations. The system allows lecturers to conduct classes either online through a built-in live video conferencing feature or offline by uploading pre-recorded audio files. In both cases, the audio is automatically transcribed, summarized into structured notes, and indexed into a searchable knowledge base. Students can then interact with an AI chatbot that answers questions using only the material covered in their specific classroom, and the responses can be delivered in the cloned voice of their own lecturer."
)

add_para(
    "The platform includes a live video conferencing environment where a lecturer can start an online class session, share their screen, and interact with students in real time. The session can be recorded in the browser using the MediaRecorder API, and the recorded file is uploaded to the backend for further processing through the same AI pipeline that handles offline lectures. This means that whether a class is conducted live or recorded separately, the students receive the same set of AI-generated notes, transcripts, and access to the RAG chatbot."
)

add_para(
    "The system is intended to function as a supplementary learning tool. It does not replace the lecturer or the classroom experience. Instead, it extends the availability of the lecturer's knowledge beyond the physical boundaries of the classroom."
)

# 3.1.1 Purpose
add_heading("3.1.1 Purpose")
add_para(
    "The purpose of this Software Requirements Specification is to establish a rigorous, comprehensive foundation for the AdhyayanShiksha platform, detailing its architectural scope, core functional capabilities, technical stack, runtime constraints, operational assumptions, user role characteristics, performance baselines, and staged delivery roadmap. It provides a formal consensus and reference contract for project guides, developers, quality assurance evaluators, and academic stakeholders involved in reviewing and deploying the system."
)

# 3.1.2 Document Conventions
add_heading("3.1.2 Document Conventions / Definitions and Abbreviations")
add_para(
    "This specification adopts standard software engineering conventions and terminology across all functional descriptions. Artificial Intelligence (AI) and Large Language Models (LLM) refer to generative reasoning pipelines utilized for semantic synthesis and contextual dialogue. Speech-to-Text (STT) and Voice Activity Detection (VAD) describe acoustic preprocessing techniques employed to identify vocal activity and filter ambient noise from spoken discourse. Retrieval-Augmented Generation (RAG) and Facebook AI Similarity Search (FAISS) designate the vector-based information retrieval mechanisms that ground AI responses in authoritative classroom transcripts. Synchronous interactions are governed by Web Real-Time Communication (WebRTC) for peer-to-peer audio-video conferencing and Server-Sent Events (SSE) for unidirectional real-time token streaming over HTTP. Underlying architectural components include Application Programming Interfaces (API), interactive User Interfaces (UI), Relational Databases (DB), JSON Web Tokens (JWT) for secure role-based session authorization, and Portable Document Format (PDF) for compiled educational artifacts."
)

# 3.1.3 Intended Audience
add_heading("3.1.3 Intended Audience and Reading Suggestions")
add_para(
    "This document is formulated for diverse academic and technical stakeholders participating in the evaluation, implementation, and utilization of the platform. Primary end-users encompass Students and Learners who require an intelligent academic companion to review classroom transcripts, examine structured conceptual summaries, complete self-assessment quizzes, and query the lecture knowledge base. Course Instructors, Lecturers, and Teaching Assistants rely on this document to understand mechanisms for administering classrooms, conducting live video sessions, curating syllabus materials, validating AI-generated notes, and activating personalized voice profiles. Academic Administrators and Institutional Evaluators will find governance, security, and curriculum alignment details relevant for institutional deployment. Finally, Software Engineers, AI/ML Developers, and Quality Assurance Specialists will utilize the document to verify microservice contracts, speech transcription pipelines, vector retrieval metrics, and security compliance."
)

# 3.1.4 Project Scope
add_heading("3.1.4 Project Scope")
add_para(
    "The scope of the AdhyayanShiksha platform encompasses the design, implementation, and deployment of an end-to-end lecture intelligence ecosystem that bridges synchronous virtual classroom instruction and asynchronous physical classroom recordings. Within this architectural boundary, the system provides secure virtual classroom provisioning with unique cryptographic invitation codes, role-enforced student enrollment workflows, and built-in WebRTC video conferencing equipped with browser-based media recording and screen sharing. For recorded or offline instruction, the platform supports multi-format audio ingestion, automated noise removal using Silero VAD, and local speech transcription via int8-quantized faster-whisper models to ensure low latency and user privacy."
)

add_para(
    "The synthesis subsystem utilizes advanced large language models to transform raw transcripts into pedagogical summaries, conceptual definitions, and multi-choice quizzes compiled into downloadable PDF files. The retrieval subsystem chunks lecture materials and uploaded course documents into isolated FAISS vector stores, powering a conversational RAG assistant that streams source-attributed explanations and delivers synthesized spoken responses through lecturer-cloned voice models via the Fish Audio API. The initial deployment focuses on delivering robust local transcription, pedagogical synthesis, and grounded query resolution, while establishing high-fidelity media pipelines for interactive virtual lectures."
)

# 3.1.5 Benefits
add_heading("3.1.5 Benefits")
add_para(
    "AdhyayanShiksha delivers significant pedagogical, operational, and institutional advantages across modern academic environments. For educators, the platform dramatically reduces the administrative and manual overhead of compiling post-lecture revision notes, preparing assessment quizzes, and answering repetitive student inquiries. For students, it democratizes access to high-quality learning materials by generating faithful, structured study notes directly from actual class discussions, ensuring that learners who miss sessions can catch up without informational gaps."
)

add_para(
    "The retrieval-augmented chatbot strictly constrains responses to verified classroom transcripts, virtually eliminating generative hallucinations and providing verifiable lecture citations. Personalizing responses through the lecturer’s cloned voice enhances engagement, retention, and student comfort. Furthermore, native WebRTC conferencing eliminates reliance on external proprietary meeting tools, while class-isolated vector indices preserve faculty teaching assets securely within institutional boundaries."
)

# 3.1.6 References
add_heading("3.1.6 References")
add_para(
    "The system architecture and implementation methodologies reference established academic literature and industry specifications. Theoretical principles of vector-grounded conversational systems are based on the foundational research of Lewis et al. on Retrieval-Augmented Generation for knowledge-intensive NLP tasks. Acoustic processing and speech recognition models are derived from OpenAI Whisper research and the faster-whisper optimization project. Real-time media streaming adheres to W3C WebRTC specifications and MDN communication protocols. Text embedding techniques utilize the Sentence Transformers library with all-MiniLM-L6-v2 models, while vector similarity calculations follow Meta Research's FAISS library documentation. Voice synthesis protocols align with the Fish Audio API specifications, and web infrastructure references the official FastAPI, ReactJS, SQLAlchemy, and PostgreSQL technical documentation."
)

# ----------------- 3.2 OVERALL DESCRIPTION -----------------
add_heading("3.2 OVERALL DESCRIPTION")
add_para(
    "This section describes the AdhyayanShiksha system at a high level, covering its relationship to existing work, its place within a broader system context, its principal features, its intended users, and the constraints and assumptions that shape its design."
)

# 3.2.1 Identification of Pre-existing Work
add_heading("3.2.1 Identification of Pre-existing Work")
add_para(
    "The proposed system integrates proven open-source models, vector search libraries, and cloud APIs into a unified learning platform rather than training foundational models from scratch. Speech-to-text conversion is handled locally using the faster-whisper implementation of OpenAI's Whisper model alongside Silero Voice Activity Detection. Semantic embeddings are computed through the sentence-transformers library using the all-MiniLM-L6-v2 model, with dense similarity indexing executed via Facebook AI Similarity Search (FAISS-CPU). High-level pedagogical reasoning, note synthesis, and conversational answers utilize the Gemini API via OpenRouter, while acoustic voice cloning and speech synthesis leverage the Fish Audio API. The web application is constructed on a ReactJS frontend paired with a Python FastAPI backend and PostgreSQL relational storage. The primary scientific and engineering contribution lies in orchestrating these distinct technologies into a seamless, class-isolated educational intelligence system."
)

# 3.2.2 Product Perspective
add_heading("3.2.2 Product Perspective")
add_para(
    "The proposed system is a web-based application designed to support digital classrooms and automated study guide compilation. It runs as a Python-based FastAPI service alongside a React frontend, utilizing local models for privacy and fast local processing. The frontend provides the dashboard UI and media streaming, while the backend coordinates user accounts, audio processing, transcription, vector search, and WebRTC signaling."
)

# 3.2.3 Product Features
add_heading("3.2.3 Product Features")
add_para(
    "The core capabilities of AdhyayanShiksha span secure identity governance, classroom administration, synchronous media delivery, lecture ingestion, cognitive synthesis, and interactive inquiry. The system provides secure user registration and role verification using JSON Web Tokens with distinct operational capabilities for educators and students. Virtual classrooms are managed through unique cryptographic invitation codes that allow instructors to audit and approve student enrollments. Synchronous instruction is facilitated through browser-native WebRTC video conferencing with screen sharing and integrated media recording, while offline instruction is supported through multi-format audio file uploads."
)

add_para(
    "Upon audio ingestion, local speech-to-text models perform noise filtering and timestamped transcription, which is subsequently synthesized by large language models into structured summaries, key concept definitions, and self-assessment quizzes exported as formatted PDF documents. Lecture transcripts and supplementary course documents are chunked and indexed into class-isolated FAISS vector repositories. These vector spaces power an interactive RAG chatbot that streams contextually grounded responses with explicit source citations and optional voice playback delivered in the lecturer's cloned voice. Comprehensive audit logs and analytics dashboards track lecture processing states and classroom inquiry patterns."
)

# 3.2.4 User Characteristics
add_heading("3.2.4 User Characteristics")
add_para(
    "The primary users of the system are divided into two distinct academic roles: educators and students, each possessing standard digital literacy without requiring specialized technical or programming skills. Course instructors and lecturers utilize modern web browsers to create classrooms, monitor enrollment queues, deliver live lectures with screen sharing, upload offline audio recordings, curate supplementary course syllabi, and review AI-generated pedagogical notes prior to student publication. Students utilize the platform to join designated classrooms via invite codes, examine chronological transcripts, read structured notes, download revision PDFs, take self-assessment quizzes, and interact with the conversational RAG chatbot. Both user groups interact through intuitive, accessible graphical user interfaces tailored to their respective educational responsibilities."
)

# 3.2.5 Operating Environment
add_heading("3.2.5 Operating Environment")
add_para(
    "The client environment requires a modern web browser supporting HTML5, WebRTC, and the MediaRecorder API, including Google Chrome version 90 or above, Microsoft Edge version 90 or above, and Mozilla Firefox version 88 or above. The server environment is supported on 64-bit Windows 10/11 or Ubuntu Linux 20.04 and higher, running a Python 3.10+ execution environment, a Uvicorn-managed FastAPI application server, and a PostgreSQL relational database. The computational processing environment executes speech transcription and dense vector embedding generation locally on the host CPU using int8-quantized faster-whisper and sentence-transformers within FastAPI background worker threads, while generative reasoning and acoustic voice cloning leverage cloud-based API endpoints."
)

# 3.2.6 Design and Implementation Constraints
add_heading("3.2.6 Design and Implementation Constraints")
add_para(
    "System design is governed by several strict engineering constraints to ensure security, responsiveness, and deployment feasibility. Multi-tenant classroom data must remain strictly isolated through independent file-based FAISS vector stores, preventing cross-classroom information leakage. Heavy computational workloads, such as acoustic transcription and vector indexing, must execute in non-blocking background threads to prevent latency on main API endpoints. High-fidelity voice cloning necessitates acquiring a clean, noise-free 30 to 60 second speech sample from the lecturer accompanied by explicit consent. Generative reasoning and acoustic synthesis remain dependent on active internet connectivity to communicate with external Gemini and Fish Audio endpoints. Real-time WebRTC conferencing relies on WebSocket signaling and requires standard browser media permissions for microphones and cameras. Finally, local development assumes CPU execution without mandatory enterprise GPU clusters or Redis dependencies, constraining transcription model selection to lightweight, quantized variants."
)

# 3.2.7 Assumptions and Dependencies
add_heading("3.2.7 Assumptions and Dependencies")
add_para(
    "Operational assumptions presume that educators record lectures in environments with manageable ambient noise using standard microphones and webcams, and that supplementary course documents consist of text-searchable PDF, DOCX, or PPTX formats. Users are expected to maintain valid credentials and respect classroom boundaries, while instructors are assumed to review AI-generated notes before publication. The platform depends upon a functional Python 3.10+ runtime, scientific libraries including faster-whisper, Silero VAD, sentence-transformers, and FAISS-CPU, active Gemini and Fish Audio API access keys, ReactJS build tooling, FastAPI and Uvicorn server packages, SQLAlchemy with PostgreSQL, and document processing libraries including ReportLab, PyPDF2, python-docx, and python-pptx."
)

# ----------------- 3.3 PRODUCT FUNCTIONALITY -----------------
add_heading("3.3 PRODUCT FUNCTIONALITY")
add_para(
    "The functional architecture of AdhyayanShiksha is structured around user-centric operations and the core lecture intelligence engine, rather than isolated utility features or generic login screens. This modular decomposition reflects how educators and learners interact with the platform while encapsulating the complex multi-modal AI data pipelines within dedicated intelligence subsystems. The system is partitioned into three foundational modules: the Lecturer Module, the Student Module, and the Lecture Intelligence Module."
)

add_heading("3.3.1 Module Details")

# Module 1: Lecturer Module
add_heading("Module 1: Lecturer Module")
add_para(
    "The Lecturer Module constitutes the administrative and instructional command center designed specifically for educators, course instructors, and academic facilitators. The primary purpose of this module is to empower instructors with comprehensive governance over their virtual academic spaces, lecture delivery workflows, pedagogical content curation, and classroom comprehension analytics. Rather than isolating security as a detached feature, role-governed authentication and session authorization are embedded as the foundational gateway of this module, ensuring that instructors securely access only their assigned institutional resources through JSON Web Tokens."
)

add_para(
    "From an operational perspective, the module enables instructors to establish dedicated virtual classrooms and automatically generate cryptographically unique alphanumeric enrollment codes. The educator maintains full authority over classroom rosters, auditing student admission requests with one-click approval or rejection. For lecture delivery, the module offers two distinct instructional modalities: a synchronous online mode and an asynchronous offline mode. In online mode, the educator launches a live virtual session powered by native WebRTC conferencing, shares desktop displays or instructional slide decks, and records the entire proceeding directly within the browser using the MediaRecorder API. In offline mode, the educator uploads pre-recorded audio files in MP3, WAV, or WebM formats captured from physical lecture halls, with visual progress indicators tracking upload status and job queuing."
)

add_para(
    "Beyond audio delivery, the Lecturer Module equips educators to enrich the classroom repository by uploading supplementary syllabus outlines, presentation files, and reference textbooks. Once the underlying intelligence engine processes a lecture, the educator is provided with dedicated editorial tools to inspect, refine, and approve the generated lecture summaries, key concept glossaries, and self-assessment quizzes prior to making them visible to enrolled learners. An integrated analytics dashboard displays historical lecture timelines, background processing statuses, and student inquiry patterns, allowing instructors to identify topics where students frequently seek clarification."
)

add_para(
    "The technical implementation of the Lecturer Module combines a responsive ReactJS educator interface with FastAPI REST endpoints and SQLAlchemy ORM models mapped to PostgreSQL database schemas. Real-time media signaling during live classes is coordinated over WebSocket channels, while media capture leverages browser MediaDevices and MediaRecorder APIs. In a representative academic scenario, an instructor initiates a classroom titled 'Data Structures and Algorithms', approves thirty student enrollment requests, conducts a live sixty-minute lecture on graph traversal algorithms while presenting visual slides, records the session, reviews the generated summary and assessment questions, and publishes the certified study guide to the classroom stream."
)

# Module 2: Student Module
add_heading("Module 2: Student Module")
add_para(
    "The Student Module provides an engaging, personalized, and AI-augmented study portal tailored specifically for enrolled learners. The objective of this module is to transform passive lecture consumption into an interactive, self-paced learning journey. The module handles student onboarding, role-verified classroom enrollment, access to chronological study guides, self-assessment comprehension testing, and personalized conversational doubt resolution grounded in actual classroom instruction."
)

add_para(
    "Upon registering and authenticating within the system, the student accesses a personalized student dashboard where they can request admission into courses by submitting the unique invitation code provided by their instructor. Once approved by the educator, the student gains access to the classroom repository, which organizes lectures in chronological sequence. For each completed lecture, the student can read the full text transcript with associated time markers, study structured pedagogical summaries that distill complex discourse into digestible concepts, and review key technical definitions. Students can also download publication-quality PDF study guides compiled by ReportLab for offline revision."
)

add_para(
    "To reinforce learning and gauge understanding, the module features an interactive self-assessment quiz panel populated with multi-choice questions generated directly from the lecture material. Students receive immediate feedback upon completing the quiz, allowing them to identify specific conceptual deficiencies. The central interactive component of the module is the conversational doubt resolution portal. Students post natural language questions regarding difficult lecture topics, and the interface streams real-time, contextually grounded answers generated strictly from their classroom's indexed materials. Each response includes verifiable citations pointing to specific lecture timestamps and presentation slide pages. Furthermore, students can activate synthesized voice playback, allowing the response to be spoken aloud in the familiar, cloned voice of their instructor."
)

add_para(
    "Technically, the Student Module is constructed using ReactJS components optimized for responsive desktop, tablet, and mobile displays. Real-time text generation is consumed through Server-Sent Events (SSE) stream handlers, while acoustic playback is managed via the HTML5 Audio interface and Web Audio API. Secure access control verifies classroom enrollment tokens before executing search queries or streaming audio. In an illustrative usage scenario, a student who missed an in-person session on 'Binary Search Trees' logs in, reviews the structured lecture summary, downloads the compiled PDF notes, completes a five-question self-assessment quiz scoring 80%, and uses the conversational assistant to clarify the difference between AVL tree balance factors and red-black tree color invariants, listening to the explanation delivered in their professor's cloned voice."
)

# Module 3: Lecture Intelligence Module
add_heading("Module 3: Lecture Intelligence Module")
add_para(
    "The Lecture Intelligence Module represents the computational core and cognitive backbone of the AdhyayanShiksha platform. The overarching purpose of this module is to ingest multi-modal classroom discourse and instructional artifacts, autonomously perform acoustic and natural language processing, construct isolated semantic vector spaces, and drive grounded conversational reasoning. The module functions entirely as an automated intelligence pipeline operating asynchronously in background worker threads, shielding the user experience from heavy computational latencies."
)

add_para(
    "The intelligence pipeline operates through five tightly integrated processing stages. The first stage, Audio Ingestion and Voice Activity Filtering, validates incoming audio files or browser-recorded media streams, checks MIME formats and duration parameters, and applies the Silero Voice Activity Detection (VAD) deep learning model to eliminate background acoustic noise, long pauses, and non-vocal audio intervals. The second stage, Speech-to-Text Acoustic Transcription, passes the filtered audio segments to a locally executed faster-whisper model utilizing int8 quantization on CPU. This produces highly accurate verbatim transcripts annotated with word-level and segment-level timestamps essential for precision citation mapping."
)

add_para(
    "The third stage, Pedagogical Knowledge and Assessment Synthesis, routes the cleaned transcript to the Gemini large language model via specialized academic prompt templates. This process extracts a cohesive 300-word conceptual summary, derives definitions for core terminology, and formulates five multiple-choice questions with answer keys and explanatory rationales. The synthesized artifacts are formatted and compiled into structured PDF documents using ReportLab. The fourth stage, Class-Isolated Semantic Indexing, segments both transcripts and uploaded course documents (PDF, DOCX, PPTX) into 512-token chunks, computes dense 384-dimensional vector embeddings using sentence-transformers (all-MiniLM-L6-v2), and indexes them into classroom-specific FAISS vector files stored in isolated directories."
)

add_para(
    "The fifth stage, Contextual RAG Retrieval and Voice-Cloned Synthesis, powers conversational doubt resolution. When a student query is received, the module verifies enrollment, calculates query embeddings, executes cosine-similarity search against the classroom's FAISS index, retrieves the top-K matching chunks, and constructs a grounded prompt for the Gemini LLM. Responses are streamed token-by-token over Server-Sent Events. Simultaneously, if audio synthesis is requested, the text payload is dispatched to the Fish Audio API conditioned upon the lecturer's pre-registered vocal profile, producing a high-fidelity synthesized WAV stream for playback. In a standard operational cycle, a 45-minute lecture recording is processed through VAD filtering and Whisper transcription within four minutes on a standard multi-core CPU, followed by thirty seconds of LLM synthesis and FAISS index generation, culminating in an immediately queryable, voice-enabled classroom knowledge base."
)

# ----------------- 3.4 EXTERNAL INTERFACE REQUIREMENTS -----------------
add_heading("3.4 EXTERNAL INTERFACE REQUIREMENTS")
add_para(
    "This section describes the interfaces through which AdhyayanShiksha interacts with its users, its software components, communication protocols, and hardware."
)

# 3.4.1 User Interface
add_heading("3.4.1 User Interface")
add_para(
    "The user interface is designed as an accessible, responsive web application that adapts seamlessly across desktop workstations, laptops, and tablets. The educator interface features dedicated management consoles for creating classrooms, reviewing student admission requests, initiating WebRTC live sessions, uploading pre-recorded lecture audio, editing AI-generated pedagogical notes, and inspecting lecture processing logs. The student interface emphasizes active learning with chronological lecture streams, synchronized transcript readers, PDF download buttons, interactive quiz panels, and the conversational doubt resolution portal. The conversational widget utilizes a split-screen design, presenting streaming text responses with explicit lecture citations on the primary panel alongside audio playback controls for the lecturer's cloned voice on the secondary panel. The live conferencing interface incorporates responsive video grids, microphone and webcam toggles, screen sharing selectors, and recording status indicators."
)

# 3.4.2 Software Interface
add_heading("3.4.2 Software Interface")
add_para(
    "The platform coordinates interactions across multiple software packages and external service interfaces. Relational data persistence is managed through SQLAlchemy ORM interfacing with a PostgreSQL database to maintain schemas for users, classrooms, lecture metadata, transcripts, notes, and session logs. Generative natural language synthesis and conversational reasoning interface with the Gemini large language model via OpenRouter API endpoints using structured JSON payloads. Acoustic voice synthesis communicates with the Fish Audio API, transmitting verified speaker voice samples and text payloads to receive synthesized WAV audio streams. Local speech transcription and voice activity filtering directly invoke Python faster-whisper and Silero VAD libraries executing on the host CPU. Document ingestion interfaces with PyPDF2, python-docx, and python-pptx to extract raw text from uploaded course materials."
)

# 3.4.3 Communication Interface
add_heading("3.4.3 Communication Interface")
add_para(
    "Communication between system tiers is governed by established networking and application layer protocols. Standard client-server transactions for user authentication, classroom management, file uploads, and metadata queries utilize RESTful HTTP endpoints with JSON data formats. Real-time media coordination for live conferencing relies on WebSocket connections to exchange WebRTC session descriptions (SDP offers and answers) and ICE candidates between browser peers. Unidirectional real-time response generation in the conversational chatbot is achieved through Server-Sent Events (SSE) over persistent HTTP connections, enabling token-by-token streaming to the frontend. Live video and audio data streams are transmitted directly between client browsers using peer-to-peer WebRTC media channels."
)

# 3.4.4 Hardware Interface
add_heading("3.4.4 Hardware Interface")
add_para(
    "The application interfaces with client and host hardware through standard browser and operating system abstractions. Audio capture utilizes client microphones accessed via the browser MediaDevices API for live WebRTC conferencing and local audio recording. Video feeds are acquired from built-in or external web cameras to stream instructor and participant video. Audio playback of synthesized voice responses and recorded lectures is routed through default system speakers or headphones via the HTML5 Audio interface. On the server side, computational operations utilize multi-core central processing units (CPU) and optional dedicated graphics processing units (NVIDIA CUDA-compatible GPU) to accelerate local faster-whisper acoustic model inference."
)

# ----------------- 3.5 NON-FUNCTIONAL REQUIREMENTS -----------------
add_heading("3.5 NON-FUNCTIONAL REQUIREMENTS")
add_para(
    "This section describes the quality attributes the system is expected to satisfy, in addition to its functional behaviour described in Section 3.3."
)

# 3.5.1 Performance
add_heading("3.5.1 Performance")
add_para(
    "The platform is engineered to maintain low latency and predictable processing throughput across typical academic workloads. Local acoustic transcription using int8-quantized faster-whisper models processes audio at a rate substantially faster than real time on multi-core CPUs, typically transcribing a one-hour lecture in under ten minutes. The RAG query engine retrieves relevant context chunks from FAISS and initiates token streaming via Server-Sent Events in under two seconds under standard operating conditions. Pedagogical summary synthesis and ReportLab PDF document compilation complete automatically within one minute following transcript availability. Synchronous WebRTC conferencing maintains smooth audio-video latency under 200 milliseconds on standard institutional broadband connections."
)

# 3.5.2 Security Requirements
add_heading("3.5.2 Security Requirements")
add_para(
    "Security is enforced through defense-in-depth principles across all platform layers. User passwords are encrypted using the salted bcrypt hashing algorithm prior to persistence in PostgreSQL, ensuring that plain-text credentials are never exposed. User authentication is managed using JSON Web Tokens (JWT) comprising short-lived 30-minute access tokens and 7-day refresh tokens. Every API route enforces role-based access control, strictly validating that students cannot perform educator actions. Multi-tenant classroom data is isolated by partitioning FAISS vector stores into distinct, class-specific directories, preventing unauthorized cross-classroom information leakage. File uploads are validated against rigorous MIME-type and size boundaries to prevent arbitrary code execution, and Cross-Origin Resource Sharing (CORS) policies are restricted to authorized client domains."
)

# 3.5.3 Reliability Requirements
add_heading("3.5.3 Reliability Requirements")
add_para(
    "The platform incorporates robust fault-tolerance mechanisms to gracefully manage external service disruptions and computational errors. If the Fish Audio synthesis API encounters downtime or rate limits, the chatbot seamlessly falls back to delivering streaming text responses while notifying the user of temporary voice synthesis unavailability. In the event of network interruptions during Gemini LLM calls, the system logs the failure and allows the educator to trigger a one-click reprocessing retry. Background processing tasks run in isolated worker threads, ensuring that an unhandled transcription exception in one lecture does not disrupt API responsiveness or affect other active users. During live conferencing, transient participant disconnections are handled gracefully, permitting students to rejoin without disturbing ongoing sessions."
)

# 3.5.4 Usability Requirements
add_heading("3.5.4 Usability Requirements")
add_para(
    "The user interface emphasizes intuitive navigation, clarity, and immediate visual feedback. The layout is fully responsive, maintaining functional consistency across workstations, laptops, and mobile tablet displays. Complex asynchronous operations, including audio upload, transcription, and vector store generation, display explicit progress indicators and real-time status labels. The conversational assistant provides immediate cognitive feedback by streaming response tokens in real time rather than requiring users to wait for complete answer generation. Navigation hierarchies between classrooms, lecture archives, revision notes, and chat widgets are streamlined to minimize cognitive friction, and system errors are surfaced as clear, actionable messages."
)

# 3.5.5 Maintainability
add_heading("3.5.5 Maintainability")
add_para(
    "The codebase adheres to a modular, layered architectural pattern that cleanly separates API routing, business service logic, and database persistence models. Environment variables and service configurations are centralized in standard configuration files, enabling smooth transitions between local development and production environments. Standard coding conventions, static type annotations in Python, and component reusability in React ensure that individual components can be tested, refactored, or enhanced with minimal ripple effects."
)

# 3.5.6 Scalability Considerations
add_heading("3.5.6 Scalability Considerations")
add_para(
    "While the baseline system is optimized for single-server collegiate deployments, the underlying architecture supports incremental horizontal and vertical scaling. The file-based FAISS vector indexing per classroom can be migrated to a distributed vector database service such as Qdrant or Pinecone as classroom volume grows. The stateless design of the FastAPI application server allows multiple worker instances to be deployed behind a reverse proxy, while the WebRTC signaling service can be separated into an independent microservice to support high concurrent conference loads."
)

# 3.5.7 Privacy and Ethics
add_heading("3.5.7 Privacy and Ethics")
add_para(
    "Ethical considerations and user privacy are prioritized across all generative features. Lecturer voice cloning requires explicit, authenticated consent from the faculty member, accompanied by a clean reference audio sample provided specifically for academic assistance. Voice models are strictly associated with the authorizing educator's profile and cannot be utilized across unauthorized classes. Course data, lecture transcripts, and student query histories remain subject to institutional data governance policies and can be permanently purged by authorized instructors."
)

# ----------------- 3.6 OPERATING ENVIRONMENT -----------------
add_heading("3.6 OPERATING ENVIRONMENT")
add_para(
    "This section describes the hardware and software environment required to develop, deploy, and run the AdhyayanShiksha platform."
)

# 3.6.1 Hardware
add_heading("3.6.1 Hardware")
add_para(
    "The minimum development and host hardware environment requires an Intel Core i3 or equivalent multi-core processor, 8 GB of system memory, 20 to 30 GB of free storage space for local development dependencies, model weights, and audio cache, and a display resolution of 1366 × 768 pixels or higher. A standard integrated or external web camera and microphone interface are required for recording and video conferencing functionality. The recommended deployment environment comprises an Intel Core i5/i7 or AMD Ryzen 5/7 processor, 16 GB of RAM or higher, high-speed solid-state drive (SSD) storage, and an optional dedicated NVIDIA GPU (GTX 1660 or higher with CUDA support) to accelerate local faster-whisper transcription inference. The architecture is engineered so that high-cost enterprise GPU clusters are unnecessary, enabling cost-effective deployment on standard collegiate infrastructure."
)

# 3.6.2 Software
add_heading("3.6.2 Software")
add_para(
    "The operating system platform supports 64-bit Windows 10/11 as well as Linux distributions such as Ubuntu 20.04 and above. The core programming languages utilized are Python for backend services and AI pipelines, JavaScript for frontend logic, alongside standard HTML and Vanilla CSS for styling. The frontend is constructed using ReactJS within a Vite build workflow, while the backend leverages the FastAPI framework running on the Uvicorn ASGI server. Local speech processing and vector operations utilize faster-whisper, Silero VAD, sentence-transformers, and FAISS-CPU. Generative reasoning and acoustic voice cloning interface with the Gemini API via OpenRouter and the Fish Audio API. Real-time communication relies on native WebRTC media APIs with FastAPI WebSocket signaling. Relational data is persisted in PostgreSQL, managed through SQLAlchemy ORM. Development tooling incorporates Visual Studio Code, Git, and GitHub for version control, and client interaction is validated on Google Chrome, Microsoft Edge, and Mozilla Firefox modern web browsers."
)

# ----------------- 3.7 DELIVERY PLAN -----------------
add_heading("3.7 DELIVERY PLAN")
add_para(
    "The platform development and deployment roadmap is structured into phased milestones, ensuring that core infrastructure, user management, intelligence pipelines, and real-time communication modules are systematically integrated, validated, and refined."
)

# Add Delivery Plan Table
table = doc.add_table(rows=len(table_data), cols=len(table_data[0]))
table.style = 'Normal Table'

for r_idx, row_vals in enumerate(table_data):
    row = table.rows[r_idx]
    for c_idx, val in enumerate(row_vals):
        cell = row.cells[c_idx]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(val)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)
        if r_idx == 0:
            run.font.bold = True

# Add borders to table
tblPr = table._tbl.tblPr
tblBorders = parse_xml(
    r'<w:tblBorders %s>'
    r'  <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>'
    r'  <w:left w:val="none"/>'
    r'  <w:bottom w:val="single" w:sz="6" w:space="0" w:color="999999"/>'
    r'  <w:right w:val="none"/>'
    r'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>'
    r'  <w:insideV w:val="none"/>'
    r'</w:tblBorders>' % nsdecls('w')
)
tblPr.append(tblBorders)

# 3.7.1 Expected Final System
add_heading("3.7.1 Expected Final System", space_before=Pt(14))
add_para(
    "The delivered AdhyayanShiksha platform provides a unified, production-grade lecture intelligence and classroom management environment. Course instructors can seamlessly conduct live interactive lectures using built-in WebRTC video conferencing with screen sharing or upload pre-recorded classroom audio files. The system autonomously cleans speech audio, performs fast local speech-to-text transcription, generates structured pedagogical study notes and comprehension quizzes, and compiles them into downloadable PDF revision guides. Transcripts and supplementary course documents are indexed into class-isolated FAISS vector stores, powering a conversational RAG assistant that streams context-grounded answers with explicit source citations. In addition, responses can be synthesized in the lecturer's cloned voice, delivering a personalized and continuous academic support experience that bridges the physical classroom and digital home learning."
)

OUTPUT_DOCX_DOCUMENTS = r"C:\Users\User\Documents\AdhyayanShiksha_SRS.docx"
OUTPUT_DOCX_WORKSPACE = r"d:\lecture_Ai\AdhyayanShiksha_SRS.docx"

doc.save(OUTPUT_DOCX_DOCUMENTS)
doc.save(OUTPUT_DOCX_WORKSPACE)
print("Successfully generated docx at both locations:")
print(" -", OUTPUT_DOCX_DOCUMENTS)
print(" -", OUTPUT_DOCX_WORKSPACE)
