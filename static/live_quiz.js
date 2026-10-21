// ======================================================
// QUESTIONS
// ======================================================
let total = 0;        // how many questions (from the server) 
const cache = {};     // cache[i] = a fetched question object

async function getQuestion(i) {
if (cache[i]) {
  return cache[i];
}
 try {
  const response = await fetch(`/api/question/${i}`); 
    // relative URL -> works locally AND on Render
  
    if (!response.ok) {
   // 404/500 won't throw on their own
   throw new Error("HTTP " + response.status);
  }
  const data = await response.json(); // parse the JSON (also async)
  cache[i] = data;
  return data;
 }
 catch (error) {
  console.log("Could not load question:", error.message); 
 }
}

// ======================================================
// APPLICATION STATE
// ======================================================
let currentQuestion = 0;
const userAnswers = [];  // the length isn't known until you fetch the count 

// ======================================================
// SAVE AN ANSWER
// ======================================================
function saveAnswer(choiceIndex) {
  userAnswers[currentQuestion] = choiceIndex;
}

// ======================================================
// NAVIGATION
// ======================================================
function goNext() {
  nextQuestion = currentQuestion + 1;
  if (nextQuestion < total) {
    currentQuestion = nextQuestion;
    renderQuestion();
  }
}

function goPrevious() {
  previousQuestion = currentQuestion - 1;
  if (previousQuestion >= 0) {
    currentQuestion = previousQuestion;
    renderQuestion();
  }
}

function goFirst() {
  if (currentQuestion > 0) {
    currentQuestion = 0;
    renderQuestion();
  }
}
function goLast() {
  if (currentQuestion < total - 1) {
    currentQuestion = total - 1;
    renderQuestion();
  }
}

// ======================================================
// CALCULATE SCORE
// ======================================================
async function calculateScore() {
  let score = 0;
  for (let i = 0; i < total; i++) {
    const question = await getQuestion(i);
    if (userAnswers[i] === question.answer) {
      score++;
    }
  }
  return score;
}

// ======================================================
// CALCULATE PERCENTAGE
// ======================================================
function calculatePercentage(score) {
  return (score / total) * 100;
}

// ======================================================
// PERFORMANCE MESSAGE
// ======================================================
function getPerformanceMessage(percentage) {
  if (percentage >= 80) {
    return "Excellent";
  } else if (percentage >= 60 && percentage < 80) {
    return "Good";
  } else if (percentage >= 50 && percentage < 60) {
    return "Pass";
  } else {
    return "Needs Improvement";
  }
}

// ======================================================
// BUILD CORRECTION
// ======================================================

async function buildCorrection() {

    let correction = "";

    for (let i = 0; i < total; i++) {

        let question = await getQuestion(i);

        let userAnswer = userAnswers[i];

        if (userAnswer === undefined) {
            userAnswer = "Not Answered";
        } else {
            userAnswer = question.choices[userAnswer];
        }

        let correctAnswer = question.choices[question.answer];

        let result;

        if (userAnswers[i] === question.answer) {
            result = "Correct";
        } else {
            result = "Incorrect";
        }

        correction += `
            <div class="correction-question">

                <h2>Question ${i + 1}</h2>

                <p><strong>Question:</strong> ${question.question}</p>

                <p><strong>Your Answer:</strong> ${userAnswer}</p>

                <p><strong>Correct Answer:</strong> ${correctAnswer}</p>

                <p><strong>Result:</strong> ${result}</p>

                <p><strong>Explanation:</strong> ${question.explanation}</p>

            </div>
        `;
    }

    return correction;
}

// ======================================================
// PROVIDED INTERFACE CODE
//
// DOM manipulation and events will be studied later.
// ======================================================

// ======================================================
// SUBMIT QUIZ
// ======================================================
async function submitQuiz() {
  const score = await calculateScore();
  const percentage = calculatePercentage(score);
  const message = getPerformanceMessage(percentage);
  const correction = await buildCorrection();
  showResults(score, percentage, message, correction);
}

async function renderQuestion() {

  const q = await getQuestion(currentQuestion);

  // --------------------------------------------------
  // QUESTION NUMBER
  // --------------------------------------------------
  document.getElementById("progress").textContent =
    `Question ${currentQuestion + 1} of ${total}`;

  // --------------------------------------------------
  // QUESTION
  // --------------------------------------------------
  document.getElementById("questionText").textContent = q.question;

  // --------------------------------------------------
  // CHOICES
  // --------------------------------------------------
  const choicesContainer = document.getElementById("choices");
  choicesContainer.innerHTML = "";
  for (let i = 0; i < q.choices.length; i++) {
    const label = document.createElement("label");
    label.className = "choice";
    const radio = document.createElement("input");
    radio.type = "radio";
    radio.name = "answer";
    radio.value = i;
    // Restore an answer previously selected
    // by the user.
    if (userAnswers[currentQuestion] === i) {
      radio.checked = true;
    }
    // When the user selects this answer,
    // save its index.
    radio.onclick = function () {
      saveAnswer(i);
    };
    label.appendChild(radio);
    label.appendChild(document.createTextNode(" " + q.choices[i]));
    choicesContainer.appendChild(label);
  }

  // --------------------------------------------------
  // NAVIGATION BUTTONS
  // --------------------------------------------------
  document.getElementById("firstBtn").disabled = currentQuestion === 0;
  document.getElementById("previousBtn").disabled = currentQuestion === 0;
  document.getElementById("nextBtn").disabled =
    currentQuestion === total - 1;
  document.getElementById("lastBtn").disabled =
    currentQuestion === total - 1;
}

// ======================================================
// DISPLAY RESULTS
// ======================================================
function showResults(score, percentage, message, correction) {
  document.getElementById("quizPanel").style.display = "none";
  document.getElementById("resultsPanel").style.display = "block";
  document.getElementById("scoreText").textContent =
    `Score: ${score} / ${total}`;
  document.getElementById("percentageText").textContent =
    `Percentage: ${percentage}%`;
  document.getElementById("performanceText").textContent = message;
  document.getElementById("correction").innerHTML = correction;
}

// ======================================================
// START APPLICATION
// ======================================================
async function init() { 

try {
    const msgCount = await fetch("/api/questions/count");

    if (!msgCount.ok) {
      throw new Error("HTTP " + msgCount.status);
    }
    const msgCountData = await msgCount.json();
    total = msgCountData.count;

      if (total > 0) {
        await renderQuestion();
      }
  }
  catch(error) {
    console.log("Could not count questions " + error.message);
  }

}

init();
