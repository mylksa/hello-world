def determine_progress4(hits, spins):
    progress_messages = [
        "Get going!",
        "On your way!",
        "Almost there!",
        "You win!"
    ]
    ratio = hits / spins if spins != 0 else 0

    index = 0
    index += (ratio > 0)              
    index += (ratio >= 0.25)         
    index += (ratio >= 0.5) and (hits < spins)

    return progress_messages[index]

def test_determine_progress(progress_function):
    assert progress_function(10, 0) == "Get going!", "Test case 1 failed"
    assert progress_function(1, 4) == "Almost there!", "Test case 2 failed"
    assert progress_function(2, 5) == "Almost there!", "Test case 3 failed"
    assert progress_function(5, 8) == "You win!", "Test case 4 failed"
    assert progress_function(4, 7) == "You win!", "Test case 5 failed"
    assert progress_function(1, 7) == "On your way!", "Test case 6 failed"
    
test_determine_progress(determine_progress4)