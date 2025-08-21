### General Information
- the idea of this file is to follow my thought process. Sometimes it reads like a diary, sometimes like documentation 
- I am not a native python developer, but it was super fun to dive into!
- probably there are some things in the codebase that feel weird to professional python developers, because you simply do it differently
- I tried to use common best practices for readability and organization, but of course, I would have liked to refactor a bit more
- there are definitely much more things to do, but I have spent around 6h so far. I used too much time on the setup, because I started with python3.13 and moved back due to incompatibilities

### setting up the repo
- check for python version (no .python-version or something like that) --> use python 3.13
- create venv (check gitignore)
- install dependencies
- pre-commit installation has some issues: 
  - updated autoflake to latest stable version (major update so hopefully it works as intended)
  - updated isort to 5.13.1 (probably to be compatible with python3.13)
- downgrading to python3.11 to be able to start the server
- create http file to test endpoints

### Database connection
- I was thinking about multiple ways to store data: sql, no-sql, in-memory
- in production systems in-memory would not be an relevant option, but for this showcase it might be
- The decision was made to use sqlite database to have a realistic implementation in the code but reduce overhead complexity

### ORM 
- i decided to use sqlmodel, because it is supposed to integrate well in fastapi
- had to upgrade pydantic for that
- I would've used sqlalchemy because of its popularity probably if this were a production system
- I would use an ORM or another library to support db migrations based on the schema

### Code organization
- I transferred the model from app.py to the types module
- although they were request/response relatet, I wanted to have the api.py more clean
- in the types module there could be a distinguishment between the models for http endpoints and business related (in the future)
- the idea to reuse the ingoing datamodel as a base for the outgoing model came from not managing both structure and not publish more information

### Tests
- way too less tests in this project but I would like to test with this strategy
  - have more pure functions and test them isolated as unit tests
  - have integration tests with in-memory db for the endpoints
  - have the worker tested as an integration test with database seed

### Application Flow
- final application flow:
  - order request is handled by the server and validated by the type
  - create Order Entity and store it in the database
  - set status on the entity as CREATED
  - respond with validated response schema
  - all orders are checked, if they have been placed, if not --> place them on the exchange
- thoughts on the flow/design
  - the easy way is to handle the request and place the order before responding
  - the problem is the guarantee we have to provide and possible downtime or performance issues on the third party
  - therefore we solely focus on accepting order request and processing them afterwards
  - this offer high scalability by our system (we still have to care about it on our side)
- thoughts on architecture
  - in a production system this async solution could be provided by a pub/sub pattern by an existing service (kafka, aws sqs or similar)
  - in this system it is POC worthy but still holds the saml async flow
- notworthy maybe: I didn't want to have a boolean on the order with something like order_placed: true/false, because status enums are scalable in terms of functionality extension

### Queue / Message Bus
- in a professional system the solution would use a pub/sub approach as described
- the provided solution can lead to problems in terms of scalability and consistency as the application should be used as a web server (single purpose) and not as a worker as well
- also using a background task to check in the order table would lead to very inefficent querying since it would have to query "all" orders
- in a python system it could be Redis + celery or a full-fledge message bus like kafka (alternatively sqs)
- for this challenge a background task from fastapi is used to showcase the architecture and Idea but not spend too much time on overhead tasks like setting up a redis

### Docs
- i created the documentation folder with an example
- this http file could be used with the idea http client (I've seen the .idea folder, so maybe that IDE is used by lemon markets ;))

### Async
- as a native TS developer this confused me a bit since python is a blocking language and fastapi not
- fastapi then should work as you expect it in TS Servers like Nest.js but as the place_order function some things are not async
- therefore I am still not sure if the solution using the executor is a best practice in fastapi, because the documentation then suggests to just not use async methods

### Bonus
- the docker container seems to work fine
- I added an example github workflow but honestly I didn't try it out, because I don't have a runner at hand
- About the system requirement (very high level): 
  - so importantly is to seperate work for the API from the updates. We can achieve this with a worker that handles connections and updates
  - this we should most likely work with a message queue which handles actions based on the incoming information
  - this can be handled by a worker or the api receives push events through endpoints
  - moreover it maybe would be nice (depending on the action) to separate the process in another service and communicate through shared state (redis,persistent) and message queues