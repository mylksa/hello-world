# Try to append to a tuple. It wont work!

survey_respondents = (1012, 1035, 1021, 1053)
# survey_respondents = survey_respondents + (1077,)
survey_respondents += (1077,)
print("Survey respondents:", survey_respondents)