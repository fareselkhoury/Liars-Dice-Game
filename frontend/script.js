// Configuration
const API_URL = 'http://localhost:5000';

// Global state
let gameHistory = {};
let availableCalls = {};
let AllCalls = {};
let order = {};

// DOM elements
let gameIdsDropdown = document.getElementById('gameIds');
let allCallsCombobox = document.getElementById('allCalls');
let button = document.getElementById('continue-button');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    const gameIdsCombobox = document.getElementById('gameIds');
    const allCallsDropdown = document.getElementById('allCalls');

    gameIdsCombobox.innerHTML = '<option value="">-- Select a game --</option>';

    gameIdsCombobox.addEventListener('change', () => {
        const selectedGameId = gameIdsCombobox.value;
        if (!selectedGameId) {
            allCallsDropdown.innerHTML = '<option value="">-- Select a call --</option>';
            clearOutput();
            return;
        }
        
        let gameIdExists = false;
        for (let i = 0; i < gameIdsDropdown.options.length; i++) {
            if (gameIdsDropdown.options[i].value === selectedGameId) {
                gameIdExists = true;
                break;
            }
        }
        
        if (availableCalls[selectedGameId]) {
            populateCallsDropdown(allCallsDropdown, availableCalls[selectedGameId]);
            showGameDetails(selectedGameId);
        } else if (gameIdExists && order[selectedGameId] === 'y' && AllCalls[selectedGameId]) {
            populateCallsDropdown(allCallsDropdown, AllCalls[selectedGameId]);
            showGameDetails(selectedGameId);
        } else {
            console.error('Selected Game ID does not exist:', selectedGameId);
        }
    });

    const startNewGameButton = document.getElementById('startNewGame');
    startNewGameButton.addEventListener('click', () => {
        gameIdsCombobox.selectedIndex = 0;
        allCallsDropdown.innerHTML = '<option value="">-- Select a call --</option>';
    });
});

function populateCallsDropdown(dropdown, calls) {
    dropdown.innerHTML = '';
    
    const emptyOption = document.createElement('option');
    emptyOption.value = '';
    emptyOption.textContent = '-- Select a call --';
    dropdown.appendChild(emptyOption);

    calls.forEach(call => {
        const option = document.createElement('option');
        option.value = call;
        option.textContent = formatCallDisplay(call);
        option.style.fontSize = '18px';
        dropdown.add(option);
    });
}

function formatCallDisplay(call) {
    if (call === 'lie') {
        return 'Call LIAR! 👿';
    }
    
    const [number, diceSides] = call.split(' ');
    const diceMap = {
        '1s': '⚀',
        '2s': '⚁',
        '3s': '⚂',
        '4s': '⚃',
        '5s': '⚄',
        '6s': '⚅'
    };
    
    return number + ' ' + (diceMap[diceSides] || diceSides);
}

function startGame() {
    button.style.display = 'none';
    clearOutput();
    
    const orderOfPlay = document.getElementById('orderOfPlay').value;
    const startButton = document.getElementById('startNewGame');
    
    startButton.disabled = true;
    startButton.textContent = 'Starting...';
    
    fetch(`${API_URL}/start_game?order_of_play=${orderOfPlay}`)
        .then(response => response.json())
        .then(data => {
            gameHistory[data.game_id] = [];
            const formattedData = formatData(data);
            gameHistory[data.game_id].push(formattedData);
            const fullHistory = gameHistory[data.game_id].join('');
            appendOutput(fullHistory);
            
            AllCalls[data.game_id] = data.all_calls || [];
            order[data.game_id] = orderOfPlay;
            
            if (orderOfPlay === 'n') {
                // AI goes first, automatically continue
                setTimeout(() => {
                    continueGame('dummy', data.game_id);
                }, 500);
            } else if (orderOfPlay === 'y' && data.all_calls) {
                populateCallsDropdown(allCallsCombobox, data.all_calls);
            }
            
            addGameIdToDropdown(data.game_id);
            
            startButton.disabled = false;
            startButton.textContent = 'Start New Game';
        })
        .catch(error => {
            console.error('Error starting game:', error);
            alert('Failed to start game. Make sure the backend server is running.');
            startButton.disabled = false;
            startButton.textContent = 'Start New Game';
        });
}

function addGameIdToDropdown(gameId) {
    const gameIdsDropdown = document.getElementById('gameIds');
    const option = document.createElement('option');
    option.value = gameId;
    option.textContent = `Game ${gameId.substring(0, 8)}...`;
    gameIdsDropdown.insertBefore(option, gameIdsDropdown.children[1]);
    option.selected = true;
}

function showGameDetails(gameId) {
    const gameDetails = gameHistory[gameId].join('');
    clearOutput();
    appendOutput(gameDetails);
}

function handleChoiceSelection() {
    const selectedChoice = document.getElementById('allCalls').value;
    if (!selectedChoice) {
        return;
    }
    
    let formattedChoice;
    if (selectedChoice === 'lie') {
        formattedChoice = 'lie';
    } else {
        const [number, diceSides] = selectedChoice.split(' ');
        formattedChoice = number + diceSides.replace('s', '');
    }
    continueGame(formattedChoice, gameIdsDropdown.value);
}

function continueGame(choice, selectedGameId) {
    if (!selectedGameId) {
        alert('Please select a game ID.');
        return;
    }
    
    // Show loading state
    const allCallsDropdown = document.getElementById('allCalls');
    allCallsDropdown.disabled = true;
    
    fetch(`${API_URL}/continue_game?game_id=${selectedGameId}&choice=${choice}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Invalid game ID or game has finished.');
            }
            return response.json();
        })
        .then(data => {
            const formattedActions = formatActions(data);
            gameHistory[selectedGameId].push(formattedActions);
            const fullHistory = gameHistory[selectedGameId].join('');
            
            clearOutput();
            appendOutput(fullHistory);
            
            // Handle game state updates
            handleGameUpdate(data, selectedGameId, formattedActions);
            
            allCallsDropdown.disabled = false;
            allCallsDropdown.selectedIndex = 0;
        })
        .catch(error => {
            alert('Error continuing game: ' + error.message);
            console.error('Error:', error);
            allCallsDropdown.disabled = false;
        });
}

function handleGameUpdate(data, selectedGameId, formattedActions) {
    let lieCalled = formattedActions.includes('Lie👿') || formattedActions.includes('lie');
    const game_finished = formattedActions.includes('wins all the rounds!');
    
    if (lieCalled && !game_finished) {
        button.style.display = 'block';
        
        // Set up the continue button
        button.onclick = () => {
            button.style.display = 'none';
            
            if (data.game_id) {
                const formattedDataString = formatData(data);
                gameHistory[selectedGameId] = [formattedDataString];
                clearOutput();
                appendOutput(formattedDataString);
                
                // Check who goes first in new round
                if (order[selectedGameId] === 'n') {
                    setTimeout(() => {
                        continueGame('dummy', selectedGameId);
                    }, 500);
                } else if (order[selectedGameId] === 'y' && AllCalls[selectedGameId]) {
                    populateCallsDropdown(allCallsCombobox, AllCalls[selectedGameId]);
                }
            }
        };
    }
    
    if (game_finished) {
        button.style.display = 'none';
        gameIdsDropdown.removeChild(
            gameIdsDropdown.querySelector(`option[value="${selectedGameId}"]`)
        );
        delete gameHistory[selectedGameId];
        delete availableCalls[selectedGameId];
        delete AllCalls[selectedGameId];
        delete order[selectedGameId];
    }
    
    if (data[selectedGameId] && data[selectedGameId].available_calls) {
        availableCalls[selectedGameId] = data[selectedGameId].available_calls;
        AllCalls[selectedGameId] = data[selectedGameId].available_calls;
        populateCallsDropdown(allCallsCombobox, availableCalls[selectedGameId]);
    }
}

function getDiceRepresentation(roll) {
    const diceUnicode = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅'];
    return `<span class="dice-face">${diceUnicode[roll - 1] || ''}</span>`;
}

function formatData(data) {
    let html = '<h2>Game Details 🔍</h2>';
    html += `<p><strong>Game ID:</strong> ${data.game_id}</p>`;
    html += `<p><strong>Dice Configuration:</strong> Human: ${data.d_player} dice, AI: ${data.d_ai} dice</p>`;
    html += `<p><strong>Total Dice:</strong> ${data.d_player + data.d_ai}</p>`;
    html += '<h2>Players</h2>';
    
    data.players.forEach((player, index) => {
        if (player.name === 'Human') {
            html += `<p><strong>Player ${index + 1}:</strong> 🧑 Human</p>`;
            html += '<p><strong>Your Dice:</strong> ';
            if (Array.isArray(player.roll)) {
                player.roll.forEach(die => {
                    html += getDiceRepresentation(die) + ' ';
                });
            }
            html += '</p>';
        } else if (player.name === 'AI') {
            html += `<p><strong>Player ${index + 1}:</strong> 🤖 GPT-4 AI</p>`;
            html += `<p><strong>AI Dice:</strong> 🔒 Hidden</p>`;
        }
    });
    
    html += '<p><em>Note: 1s (⚀) count as wilds/jokers</em></p>';
    
    return html;
}

function formatActions(data) {
    let html = '<hr>';
    
    data.actions.forEach(action => {
        if (action.call_human) {
            html += `<p><strong>🧑 Human:</strong> ${formatCallDisplay(action.call_human)}</p>`;
        }
        if (action.call_AI) {
            html += `<p><strong>🤖 AI:</strong> ${formatCallDisplay(action.call_AI)}</p>`;
        }
        if (action.rolls) {
            html += `<p><strong>🎲 Revealed Dice:</strong> ${formatRolls(action.rolls)}</p>`;
        }
        if (action.result) {
            html += `<p><strong>📊 Result:</strong> ${action.result}</p>`;
        }
        if (action.winner_loser) {
            html += `<p><strong>🏆 Outcome:</strong> ${action.winner_loser}</p>`;
        }
        if (action.score) {
            html += `<p><strong>📈 Score:</strong> ${action.score}</p>`;
        }
        if (action.overall_result) {
            html += `<p style="font-size: 1.3em; color: #667eea;"><strong>🎉 ${action.overall_result}</strong></p>`;
        }
        if (action.error) {
            html += `<p style="color: red;"><strong>⚠️ Error:</strong> ${action.error}</p>`;
        }
    });
    
    return html;
}

function formatRolls(rollText) {
    return rollText.replace(/\d/g, match => {
        const num = parseInt(match);
        return num >= 1 && num <= 6 ? getDiceRepresentation(num) : match;
    });
}

function appendOutput(content) {
    document.getElementById('output').innerHTML = content;
}

function clearOutput() {
    document.getElementById('output').innerHTML = '';
}
