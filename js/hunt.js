// Fourteen pieces of code for the quiet hunt. Most of them hide one of the six bugs, and two are clean.
export const HIDDEN = [
  { bug: 'sql-injection', code: `$id = $_GET['id'];\n$row = $db->query("SELECT * FROM users WHERE id = $id");`, why: 'The id lands straight in the command. It does not even need a quote, because there are none around it.' },
  { bug: 'sql-injection', code: 'const { rows } = await db.query(\n  `SELECT * FROM orders ORDER BY ${req.query.sort}`);', why: 'A sort order cannot be a parameter, so it has to come from a fixed list of columns.' },
  { bug: 'stored-xss', code: 'for (const review of reviews)\n  list.innerHTML += `<li>${review.text}</li>`;', why: 'Somebody else wrote the review, and innerHTML reads it as HTML.' },
  { bug: 'stored-xss', code: '<p>{{ comment.text | safe }}</p>', why: 'The word safe switches the escaping off, for text that a stranger wrote.' },
  { bug: 'access-control', code: "app.get('/orders/:id', login, async (req, res) =>\n  res.json(await Order.findById(req.params.id)));", why: 'The login check knows who you are. Nothing asks whose order it is.' },
  { bug: 'access-control', code: '@login_required\ndef delete_photo(request, number):\n    Photo.objects.get(id=number).delete()', why: 'Every account can delete every photo. The owner belongs in the question.' },
  { bug: 'path-traversal', code: "app.get('/report', (req, res) =>\n  res.end(fs.readFileSync('/srv/reports/' + req.query.file)));", why: 'A name that starts with ../ leads out of the folder with the reports.' },
  { bug: 'path-traversal', code: "for entry in archive.namelist():\n    with open(FOLDER + '/' + entry, 'wb') as file:\n        file.write(archive.read(entry))", why: 'The names inside an archive come from strangers as well. This one is known as Zip Slip.' },
  { bug: 'ssrf', code: "@app.post('/webhook/test')\ndef test_webhook():\n    return requests.post(request.form['url'], json=SAMPLE).text", why: 'The server calls every address it is given, and even shows you the answer.' },
  { bug: 'ssrf', code: 'const picture = await fetch(req.body.avatarUrl);\nawait save(req.user, await picture.arrayBuffer());', why: 'The address of a picture can also point into the internal network.' },
  { bug: 'mass-assignment', code: "app.patch('/me', login, async (req, res) =>\n  res.json(await User.findByIdAndUpdate(req.user.id, req.body)));", why: 'The whole body goes into the record. A role in it goes in as well.' },
  { bug: 'mass-assignment', code: '@user.update(params[:user].permit!)', why: 'permit! lets every field through. permit(:name, :city) names the two that may change.' },
  { bug: 'none', code: 'rows = db.execute(\n    "SELECT * FROM books WHERE title = ?", [request.args["title"]])', why: 'The value travels on its own and stays a value. Not every piece of code has a bug.' },
  { bug: 'none', code: "note.textContent = await (await fetch('/note')).text();", why: 'textContent never reads HTML, whatever the note says.' },
];
