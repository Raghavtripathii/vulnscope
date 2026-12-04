# Pilot form content (paste into one Google Form, sections in this order)

## Section 1: Consent
Text: "This is a small study for a college project on a code-security learning tool. Taking part is voluntary and has no effect on your grades. Your results are used only as an anonymous ID (P01, P02, ...) in a research paper. Your email is used only to match your answers to your site account and is never published. You can stop at any time."
- College email (short answer, required)
- Group given by the organiser: A or B (multiple choice, required)
- I agree to take part and for my anonymous results to be used in a research paper (checkbox, required)

## Section 2: Pre-quiz (no tool, no searching, no phones)
1. A program builds a query as: "SELECT * FROM users WHERE name='" + name + "'". Which input would let an attacker get past the check?
   a) <script>alert(1)</script>
   b) ' OR '1'='1
   c) ../../etc/passwd
   d) a very long string
2. What is the best way to prevent SQL injection?
   a) Remove the quote characters yourself
   b) Hide the error messages
   c) Use parameterised queries
   d) Make usernames lowercase
3. Which line has a cross-site scripting (XSS) risk?
   a) el.textContent = userInput
   b) console.log(userInput)
   c) el.setAttribute("data-id", 5)
   d) el.innerHTML = userInput
4. Where should an API key be kept?
   a) In an environment variable or secret store outside the code
   b) In a constant at the top of the file
   c) In a code comment
   d) In a public README
5. Why is storing passwords with MD5 a problem?
   a) It is too slow
   b) It is too long
   c) It is fast and unsalted, so stolen hashes can be cracked quickly
   d) Databases do not support it

## Section 3: Tasks (done on the VulnScope site, see pilot_tasks.md)
For each task, paste your FINAL fixed code (long answer, one box per task):
- Task 1 final code
- Task 2 final code
- Task 3 final code
- Task 4 final code
Then: Did you press "Explain this issue" at any point? (Yes / No)

## Section 4: Post-quiz (no tool, no searching, no phones)
1. What is wrong with this code?  db.execute(f"DELETE FROM notes WHERE id = {note_id}")
   a) Nothing is wrong
   b) f-strings are slow
   c) note_id could contain SQL that changes the query
   d) DELETE is not allowed
2. Which line is safe?
   a) cur.execute(f"SELECT * FROM t WHERE a = '{a}'")
   b) cur.execute("SELECT * FROM t WHERE a = '" + a + "'")
   c) cur.execute("SELECT * FROM t WHERE a = " + a.replace("'", ""))
   d) cur.execute("SELECT * FROM t WHERE a = ?", (a,))
3. A page shows a user's comment with  div.innerHTML = comment.  What can an attacker do?
   a) Make the comment run JavaScript in other users' browsers
   b) Crash the server
   c) Read the database directly
   d) Nothing
4. A developer pushes a file containing DB_PASSWORD = "abc123" to GitHub. What is the best response?
   a) Delete the file in the next commit
   b) Change the password, then move it to an environment variable
   c) Make the repository private and keep the password
   d) Rename the variable
5. Which is the most secure way to store a password?
   a) sha1(password)
   b) base64 of the password
   c) bcrypt with a per-user salt
   d) md5 applied twice

## Section 5: Survey (1 = strongly disagree, 5 = strongly agree)
1. The tool's output was easy to understand.
2. I understood why each piece of code was vulnerable.
3. I felt confident fixing the problems.
4. I would trust this tool's advice.
5. (Group A only) The explanation helped me fix the code.
Open question: What was most confusing or most helpful?