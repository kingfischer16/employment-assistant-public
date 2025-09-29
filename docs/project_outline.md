# Project Outline
## Summary
This is a continually developing AI-powered application to assist users with evaluating whether or not a job description is a good fit for their experience and skills. The details described herein are tentative and are subject to change as the project develops.

## Project Details

**Name:** Applyza

**Target URL:** `https://www.applyza.ai`

**Technology stack:**
 - Back end: Python backend (FastAPI)
 - Front end: React.js
 - Data control: Azure hosted secure SQL database for user data and generated content
 - Generative AI: thinking LLM for generative content, currently considering `Deepseek v3`, `gpt-oss-120b`, `GLM 4.5`, others as suited
 - Authentication: federated login with LinkedIn (ideally), Google, Facebook, etc.

**Unique Value Proposition:** Many sites help find jobs, Applyza compares your experience, goals, character strengths and values against the job description to evaluate the applicants suitability for the position, the strategy for approaching the application, as well as generating custom CV and cover letter tailored to the target position. Save time by applying to positions for which you are well suited, and ensure your application rises to the top admist hundreds of other applications in a world where you're being sorted by AI screening from the start.

**Potential Customers:**
 - Individual consumers: Single people that are looking for a job and want to evaluate what jobs are worth applying to as well as generating customized CVs and cover letters.
 - Recruiting agencies: Often have a large database of candidates and have to manually compare candidates to job applications to find a suitable fit. This will speed up the process of fitting people to vacancies.
 - Enterprises: Companies with a large number of employees looking to better utilize internal employee expertise.

## Architecture
### React Web App Layout
The app will be a sleek, modern, but familiar implementation of sidebar menus and tabs. The left sidebar options will be as follows, from top to bottom:
 - Experience
 - Preferences
 - Applications
 - Settings (at bottom of page column)

There will also be an "About" section at the top right. The expected contents of each of these sections and potential input formats are described below.

#### Experience
This is the collection of the user's work experinece, accomplishments, responsibilities, skills, certifications, and so on. There will be an option to import this section from LinkedIn, since it is likely that the user will already have such a profile. The "Experience" pane will have a number of tabs, as follows:
 - **Employment:** Employment history, places and durations where the user has worked, and the responsibilities and accomplishments at each.
 - **Skills:** Collection of technical skills (e.g. programming languages, software tools, techniques, methods, etc.).
 - **Certifications:** Official and accredited certifications that have been obtained.
 - **Character strengths:** E.g. problem solving, people management, strategic planning, etc.

#### Preferences
Preferences, desires, and outlook for determining a fit for a new position. Requires the user to know themselves, and possibly introspect on what they really want in a new position. The following tabs should be available:
 - **Values:** List of values such as work-life balance, autonomy, recognition, creativity, etc., that the user holds in regard to their work they are seeking. Will be a list of values to be given a rating of 1 to 5.
 - **Culture:** The workplace culture which the user is seeking.
 - **Goals:** 1-2 year and 3-5 year goals the user has for their career.
 - **~~Deal Breakers~~:** *REMOVED - Deemed not necessary for MVP functionality.*

#### Applications
The collection of job applications to which the user is evaluating. This will not directly open a page of tabs, but instead a list of applications by the position, company, and date created. There will also be the option to create a new application. Creating a new application or choosing to work with an existing one will take the user to a page with the following tabs:
 - Job Description: Text input of the job description, or import it from a link. Optionally add the company website so some information about the company can be retrieved (e.g. from the company "About" page).
 - Evalutaion: Describes the evaluation of the user's fit for the position, what parts of the description they match, what they don't and how well the user's preferences and experience match the job and company. Ends with a rating on several factors and a recommendation of whether to apply or not. User must initiate generation of the evaluation (and strategy is created at the same time) with a button press, then can view it, and choose to edit and save edits if desired. The generated evaluations are saved in the database, and new generation attempts will create new versions.
 - Strategy: A short description of the application strategy, what parts of the user's experience to promote, and what weaknesses to address (and how to do it in a positive light). Also recommends tips for preparing for the interview, what to study and research, questions to ask at the interview. Some things cannot be studied for in a short amount of time before an interview, e.g. getting a new skill certification might take months to acquire and is not feasible in the 2-4 weeks between application and interview. Generation and editing details follow the evaluation step.
 - CV: A custom, tailored CV to be most relevant to the position. Similar to the evaluation, the user can choose to generate a new tailored CV, and then choose to edit and save the CV for the specific job. Additionally the user can choose to export the CV as a PDF.
 - Cover letter: A specially tailored cover letter to the job description, based on the job description, user details and experience, goals, values, and application strategy. User can choose length (word count), style (professional, enthusiastic, playful, etc.), and other options before generation. New generations are also saved as new versions that can be retrieved.

### Generative Content
Generative content is limited to three instances:
 - **Job Evaluation:** LLM compares the applicant's information, experience, and preferneces against the job description and evaluates how well the applicant fits the position (percentage match of applicant experience to job requirements and responsibilities and company/culture fit), as well as a strategy for application that involves what applicant information to emphasize, what shortcomings to address, and any preparation (e.g. study) the applicant should do in the event they get an interview. Support for multiple languages should be built after MVP.
 - **Cover Letter Writing:** Based on the job description and the applicant information, as well as user input that dictates style, length, and tone, the LLM writes a cover letter that emphasizes applicant experience and career interests and goals relevant to the job description, as well as accounts for anything that might be missing in a positive light (e.g. comparison to something different but similar in applicant's experience, or frame it as a learning opportunity). Support for multiple languages should be built after MVP.
 - **CV Writing:** Based on the job description and the applicant experience history, constructs a CV that highlight relevant experience that is of interest to the hiring manager, as well as ensures relevant keywords are incorporated so the CV gets chosen by any automated systems. Support for multiple languages should be built after MVP.

#### Models
Preliminary tests indicate that thinking models perform better since the evaluation and writing tasks are more involved than what small or non-thinking models excel at. Testing will be needed. Current models of interest are `Deepseek v3`, `gpt-oss-120b`, `GLM 4.5`, as well as Google's Gemini models. Notably the model endpoints should be private, we will not be sending user information to public endpoints and data should not be sold or otherwise used for reasons other than generating evaluations and documents for users and maintaining and improving the systems which do so.

#### Prompts
Prompts are to be generated procedurally from hard-coded prompts (i.e. instructions for evaluating applicant experience against job descriptions, how to write letters), stored applicant information, imported job descriptions, and user choices in the interface (e.g. checkboxes and radio buttons indicating length, style, tone, other options). Chat functionality is not required, LLM submissions will be one-shot, ideally with structured output, and may have to parsed for specific output (e.g. job fit evaulation feedback and rating vs application strategy).

### Back end
Python and FastAPI are expected to be used for the back end. The front end should be aesthetic and layout oriented, but all options should come from the back end. The API needs to handle authentication, and retrieve and build complete page information for the users (e.g. account information, job descriptions). Back end code will handle querying the database and assembling prompts, as well as sanitizing input and ensuring users are only seeing their own data. Additionally, the back end should keep track of user account information regarding free trials and expenditure of purchased tokens (see monetization strategy).

We will use type hints and pydantic models to ensure data that is passed back and forth is validated and so we avoid type and input errors, or at least handle them correctly.

#### Functions
Much more to come, especially during development (refer to actual code) but I expect some of the functions will be similar to what follows:
 - `build_evaluation_prompt(applicant_information: str, applicant_experience: str, applicant_preferences, job_description: str, company_info: str | None)`: Builds the prompt from user information and hard-coded evaluation instructions.
 - `build_cover_letter__writing_prompt(applicant_information: str, applicant_experience: str, applicant_preferences, desired_length_words: int, desired_style: str, job_description: str, company_info: str | None)`: Builds the prompt from user information and hard-coded cover letter writing instructions, as well as user options.
 - `build_cv_writing_prompt(applicant_information: str, applicant_experience: str, applicant_preferences, desired_length_pages: int, job_description: str, company_info: str | None)`: Builds the prompt from user information and hard-coded CV writing instructions, as well as user options.
 - `get_applicant_information(applicant_id: UUID)`: SQL code, database calls, and string manipulation to assemble the applicant information for the input prompts.
 - `get_applicant_experience(applicant_id: UUID)`: SQL code, database calls, and string manipulation to assemble applicant experience for the input prompts.
 - `get_applicant_preferences(applicant_id: UUID)`: SQL code, database calls, and string manipulation to assemble applicant preferences for the input prompts.
 - `register_transaction_debit(applicant_id: UUID, generation_type: Literal['evaluation', 'cv', 'cover_letter'], generation_id: UUID)`: Debits the user account one token for the executed generation event, registers the type and datetime and links to  the specific generated content.
 - `register_transaction_credit(applicant_id: UUID, credit_amount: int)`: Credits the user's account with a number of tokens, either purchased or granted from admin.
 - `scrape_company_info(url: str)`: Provided the company URL (or perhaps later we can scrape it from the job description), we get some information about the company, what they do, culture, size, values, etc. This might not be needed for the MVP, but can help ascertain whether the job and company is a fit for the applicant, beyond simply experience. Can also check the company rating on ratings sites to potentially warn the user about scandals or poor ratings from employees. 
 - `scrape_applicant_experience(linkedin_url: str)`: Gets the applicant experience from LinkedIn, including work history/responsibilities/accomplishments, certifications, skills, etc. Populates the separate experience tables (`employment_history`, `skills`, `certifications`, `character_strengths`).
 - `invoke_llm(prompt: str)`:  The actual LLM API is hidden behind this generic function that just takes any prompt and returns the output string. Consider having a way to have different LLMs for different use (though current this is not necessary, we may discover that different models perform better on different tasks).

Additionally, each table should have a dedicated update function that can validate and sanitize input before updating table data.

### Database
Initially we envision a SQL database that keeps track of all user and account information. Current table schema is as follows (subject to change):
 - **`users`:** Table of unique users, unique user IDs (UUID format), user information (D.O.B., location, etc.), email addresses, etc.
 - **`employment_history`:** User work history with specific job details, responsibilities, achievements, and employment types. Each row represents a single position.
 - **`skills`:** Technical and professional skills with proficiency levels, years of experience, and usage details. Each row represents a single skill.
 - **`certifications`:** Professional certifications and credentials with issuing organizations, dates, and verification details. Each row represents a single certification.
 - **`character_strengths`:** Personal strengths and attributes with self-ratings and examples. Each row represents a single character strength.
 - **`values`:** Work values with importance ratings (1-5 scale) and descriptions. Each row represents a single value.
 - **`culture_preferences`:** Workplace culture preferences with importance levels and detailed descriptions. Each row represents a single preference.
 - **`career_goals`:** Short-term and long-term career objectives with timelines and categories. Each row represents a single goal.
 - **`payment`:** Payment information for each user. E.g. credit card number, paypal account, google/apple pay, etc, linked to `users` table.
 - **`transactions`:** Account of transactions (credits and debits) of tokens or "activations" of models, one token for generation event (e.g. one job evaluation costs one token). Information inlcudes the UUID for the transaction, assignment to the user's UUID, whether it was a credit (adding tokens to account) or debit (removing tokens from account), number of tokens moved in the transaction, UTC datetime stamp, token balance in the user's account after the completion of the transaction, indicator that the transaction was successful (boolean, binary) and reason if the transaction was not successful. Not sure if this is how the failed transactions should be handled. Also should link to a generation event (evaluation, CV, cover letter writing) in the event that the transaction was a debit (this is the only way tokens are spent). This link to generation will link to the table where generated text is stored.
 - **`job_descriptions`:** Collection of the job descriptions uploaded by the applicants. This will sort of act as "cases" for the users as each job description represents a potential job application, which may include one or more of the evaluation, CV writing, and/or cover letter writing steps. Uploading job descriptions does not cost tokens as nothing is generated using LLM.
 - **`company_information`:** Collection of company information as scraped from the company URL, links to `job_descriptions` 1:1.
 - **`generated_evaluations`:** Collection of the evaluations generated by the LLMs. Links to the user's UUID, the transaction UUID accounting for the consumption of tokens, link to the job description, the full input prompt, the full ouptut contents, UTC datetime stamp, and generated "version" (generation number for a specific job description). Additionally, later features will allow the users to edit the response after generation and save it which will potentially over-write what has been written here. Initially I would also like to include the complete input prompt, we can evaluate if this should continue beyond the MVP.
 - **`generated_cv`:** Collection fo the generated CVs, multiple rows can link to a single row of `job_descriptions`. Includes generation date, "version" number increments per generated CV per job description (i.e. each job description can have more than one generated CV, with the version number incremented by one per generation, using the `date_generated` to order the versions). Initially I would also like to include the complete input prompt, we can evaluate if this should continue beyond the MVP.
 - **`generated_cover_letters`:** Collection fo the generated cover letters, multiple rows can link to a single row of `job_descriptions`. Includes generation date, "version" number increments per generated cover letter per job description (i.e. each job description can have more than one generated cover letter, with the version number incremented by one per generation, using the `date_generated` to order the versions). Initially I would also like to include the complete input prompt, we can evaluate if this should continue beyond the MVP.

Note that for the storage of the long text data (i.e. the input prompts and LLM output), we may want to explore using some kind of file or document store or data lake to store these separately as markdown files instead of storing the text directly in the SQL database. Though to start it will be simpler to just store text in the database, and each document should be below 10000 characters.

## Multi-Language Support (Beta Phase - European Launch)
**Implementation Timeline:** Before or during beta testing for European market launch

### Account Language Settings
- **Language Selector**: Dropdown in account settings to set primary account language
- **Application UI**: All text, instructions, and buttons displayed in selected account language
- **Default Behavior**: Account language becomes default for all new job applications
- **Supported Languages**: Initially target major European languages (English, German, French, Spanish, Italian, Dutch)

### Document Generation Language Support
- **CV Generation**: Option to generate CV in multiple languages per job application
- **Cover Letter Generation**: Option to generate cover letter in multiple languages per job application
- **Language Persistence**: Generation language choice is "sticky" per job application
  - Each job application remembers the selected language for CV generation
  - Each job application remembers the selected language for cover letter generation
  - Language preferences persist between user sessions
- **Default Language**: Account language is always the default for new applications
- **Language Independence**: Users can apply to different jobs in different languages as needed

### Technical Implementation Requirements
- **Database Schema**: Add language fields to user accounts and generation tables
- **LLM Integration**: Multi-language prompt engineering for content generation
- **Frontend Localization**: Internationalization (i18n) framework for UI text
- **Language Detection**: Optional auto-detection of job description language for suggestions

## Monetization
Alpha (initial private MVP) will not have monetization, as it will be limited in use to the developer alone, though the transaction table will be working, the developer will simply manually credit the amount of tokens, but the transctions table should be working properly. Closed beta (second MVP, for other users known to developer) will involve manually credited tokens to select people (25 or 50 tokens) so they can have several generation attempts. Open beta will be the last MVP, open to the public but limited in seats, with limited free tokens (10 or 20) and a working payment system. Initially I think 10USD should get a user 50 tokens, with tokens resetting every 30 days. Investigation into monetization strategy needs to be done.

## Security
There are several security concerns

### User Data Security
Since we will be keeping records of user employment history, locations (city and country, not addresses), email addresses, and potentially other information, we need to keep the data secure as it is classified as personally-identifiable information (PII). This means that API injection attacks should not allow malicious users in any way to access user data to which they are not privileged. Additionally, it means the SQL database must be secure as well, so SQL injection and other attacks must not be possible. All industry standards in personal and database security must be implemented before the first live beta with real users.

### Platform and AI Security
The platform (front end, hosting plaform) should only be accessed by the approved application administrator and nothing else. Additionally, it should not be possible through any means (including user data entry, API attacks, etc.) to create unauthorized API calls to the LLM service or abuse it. All LLM API calls should debit a users account. Ultimately we need to secure the LLM API calls as uncontrolled, excessive, and abusive unauthorized use of the LLM API will incur significant costs that will cause severe financial distress to the application owner.
