# Copyright Mozilla Foundation
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from __future__ import annotations

from textwrap import dedent
from unittest import SkipTest, TestCase

from moz.l10n.formats import Format
from moz.l10n.model import (
    CatchallKey,
    Comment,
    Entry,
    Expression,
    Markup,
    Metadata,
    PatternMessage,
    Resource,
    Section,
    SelectMessage,
    VariableRef,
)

from . import get_test_resource

try:
    from moz.l10n.formats.android import (
        android_parse,
        android_parse_message,
        android_serialize,
        android_serialize_message,
    )
except ImportError:
    raise SkipTest("Requires [xml] extra")

source = get_test_resource("strings.xml")


class TestAndroid(TestCase):
    def test_parse(self):
        res = android_parse(source)
        assert res == Resource(
            Format.android,
            comment="Test translation file.\n"
            "Any copyright is dedicated to the Public Domain.\n"
            "http://creativecommons.org/publicdomain/zero/1.0/",
            meta=[Metadata("xmlns:xliff", "urn:oasis:names:tc:xliff:document:1.2")],
            sections=[
                Section(
                    ("!ENTITY",),
                    [
                        Entry(("foo",), PatternMessage(["Foo"])),
                        Entry(
                            ("bar",),
                            PatternMessage(
                                [
                                    "Bar ",
                                    Expression(VariableRef("foo"), "entity"),
                                ]
                            ),
                        ),
                    ],
                ),
                Section(
                    (),
                    [
                        Entry(("one",), PatternMessage([])),
                        Entry(("two",), PatternMessage([])),
                        Entry(("three",), PatternMessage(["value"]), comment="bar"),
                        Entry(
                            ("four",),
                            PatternMessage(["multi-line comment"]),
                            comment="bar\n\nfoo",
                        ),
                        Entry(
                            ("five",),
                            PatternMessage([Expression("@string/three", "reference")]),
                            meta=[Metadata("translatable", "false")],
                        ),
                        Comment("standalone"),
                        Entry(
                            ("welcome",),
                            PatternMessage(
                                [
                                    "Welcome to ",
                                    Markup("open", "b"),
                                    Expression(VariableRef("foo"), "entity"),
                                    Markup("close", "b"),
                                    "!",
                                ]
                            ),
                        ),
                        Entry(
                            ("placeholders",),
                            PatternMessage(
                                [
                                    "Hello, ",
                                    Expression(
                                        VariableRef("arg1"),
                                        "string",
                                        attributes={"source": "%1$s"},
                                    ),
                                    "! You have ",
                                    Expression(
                                        VariableRef("arg2"),
                                        "integer",
                                        attributes={"source": "%2$d"},
                                    ),
                                    " new messages.",
                                    Expression("%", attributes={"source": "%%"}),
                                    Expression("\n", attributes={"source": "%n"}),
                                ]
                            ),
                        ),
                        Entry(
                            ("real_html",),
                            PatternMessage(
                                [
                                    "Hello, ",
                                    Expression(
                                        VariableRef("arg1"),
                                        "string",
                                        attributes={"source": "%1$s"},
                                    ),
                                    "! You have ",
                                    Markup("open", "b"),
                                    Expression(
                                        VariableRef("arg2"),
                                        "integer",
                                        attributes={"source": "%2$d"},
                                    ),
                                    " new messages",
                                    Markup("close", "b"),
                                    ".",
                                ]
                            ),
                        ),
                        Entry(
                            ("escaped_html",),
                            PatternMessage(
                                [
                                    "Hello, ",
                                    Expression(
                                        VariableRef("arg1"),
                                        "string",
                                        attributes={"source": "%1$s"},
                                    ),
                                    "! You have ",
                                    Expression("<b>", "html"),
                                    Expression(
                                        VariableRef("arg2"),
                                        "integer",
                                        attributes={"source": "%2$d"},
                                    ),
                                    " new messages",
                                    Expression("</b>", "html"),
                                    ".",
                                ]
                            ),
                        ),
                        Entry(
                            ("protected",),
                            PatternMessage(
                                [
                                    "Hello, ",
                                    Expression(
                                        VariableRef("user"),
                                        "xliff:g",
                                        {"id": "user", "example": "Bob"},
                                        attributes={
                                            "translate": "no",
                                            "source": "%1$s",
                                        },
                                    ),
                                    "! You have ",
                                    Expression(
                                        VariableRef("count"),
                                        "xliff:g",
                                        {"id": "count"},
                                        attributes={
                                            "translate": "no",
                                            "source": "%2$d",
                                        },
                                    ),
                                    " new messages.",
                                ]
                            ),
                        ),
                        Entry(
                            ("nested_protections",),
                            PatternMessage(
                                [
                                    "Welcome to ",
                                    Markup(
                                        "open",
                                        "xliff:g",
                                        attributes={"translate": "no"},
                                    ),
                                    Markup("open", "b"),
                                    Expression("Foo", attributes={"translate": "no"}),
                                    Markup("close", "b"),
                                    "!",
                                    Markup(
                                        "close",
                                        "xliff:g",
                                        attributes={"translate": "no"},
                                    ),
                                ]
                            ),
                        ),
                        Entry(
                            ("datetime",),
                            PatternMessage(
                                [
                                    "Birthday: ",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$tm"},
                                    ),
                                    " ",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$te"},
                                    ),
                                    ",",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$tY"},
                                    ),
                                ]
                            ),
                        ),
                        Entry(("ws_trimmed",), PatternMessage([])),
                        Entry(
                            ("ws_quoted",),
                            PatternMessage([" \u0020 \u2008\n    \u2003"]),
                        ),
                        Entry(
                            ("ws_escaped",),
                            PatternMessage(["\u0020 \u2008 \u2003"]),
                        ),
                        Entry(
                            ("ws_with_entities",),
                            PatternMessage(
                                [
                                    "one ",
                                    Expression(
                                        VariableRef("foo"),
                                        "entity",
                                        attributes={"translate": "no"},
                                    ),
                                    Expression(" two ", attributes={"translate": "no"}),
                                    Expression(
                                        VariableRef("bar"),
                                        "entity",
                                        attributes={"translate": "no"},
                                    ),
                                    " three",
                                ]
                            ),
                        ),
                        Entry(
                            ("ws_with_html",),
                            PatternMessage(
                                [
                                    "one",
                                    Markup("open", "b"),
                                    " two ",
                                    Markup("close", "b"),
                                    "three",
                                ]
                            ),
                        ),
                        Entry(("control_chars",), PatternMessage(["\u0000 \u0001"])),
                        Entry(
                            ("percent",),
                            PatternMessage(
                                [Expression("%", attributes={"source": "%%"})]
                            ),
                        ),
                        Entry(("single_quote",), PatternMessage(["They're great"])),
                        Entry(("double_quotes",), PatternMessage(['They are "great"'])),
                        Entry(
                            ("both_quotes",),
                            PatternMessage(['They\'re really "great"']),
                        ),
                        Entry(
                            ("foo",),
                            PatternMessage(
                                [
                                    'Foo Bar <a href="foo?id=',
                                    Expression(
                                        VariableRef("arg"),
                                        "string",
                                        attributes={"source": "%s"},
                                    ),
                                    '">baz',
                                    Expression("</a>", "html"),
                                    " is cool",
                                ]
                            ),
                        ),
                        Entry(
                            ("busy",),
                            PatternMessage(
                                [
                                    "Sorry, ",
                                    Expression(VariableRef("foo"), "entity"),
                                    " is ",
                                    Expression("<i>", "html"),
                                    "not available",
                                    Expression("</i>", "html"),
                                    " just now.",
                                ]
                            ),
                        ),
                        Entry(("planets_array", "0"), PatternMessage(["Mercury"])),
                        Entry(("planets_array", "1"), PatternMessage(["Venus"])),
                        Entry(("planets_array", "2"), PatternMessage(["Earth"])),
                        Entry(("planets_array", "3"), PatternMessage(["Mars"])),
                        Entry(
                            ("numberOfSongsAvailable",),
                            SelectMessage(
                                declarations={
                                    "quantity": Expression(
                                        VariableRef("quantity"),
                                        "number",
                                    )
                                },
                                selectors=(VariableRef("quantity"),),
                                variants={
                                    ("one",): [
                                        Expression(
                                            VariableRef("arg"),
                                            "integer",
                                            attributes={"source": "%d"},
                                        ),
                                        " song found.",
                                    ],
                                    (CatchallKey("other"),): [
                                        Expression(
                                            VariableRef("arg"),
                                            "integer",
                                            attributes={"source": "%d"},
                                        ),
                                        " songs found.",
                                    ],
                                },
                            ),
                            comment=dedent(
                                """\
                                    As a developer, you should always supply "one" and "other"
                                    strings. Your translators will know which strings are actually
                                    needed for their language. Always include %d in "one" because
                                    translators will need to use %d for languages where "one"
                                    doesn't mean 1."""
                            ),
                        ),
                        Entry(
                            ("numberOfSongsAvailable_pl",),
                            SelectMessage(
                                declarations={
                                    "quantity": Expression(
                                        VariableRef("quantity"),
                                        "number",
                                    )
                                },
                                selectors=(VariableRef("quantity"),),
                                variants={
                                    ("one",): [
                                        "Znaleziono ",
                                        Expression(
                                            VariableRef("arg"),
                                            "integer",
                                            attributes={"source": "%d"},
                                        ),
                                        " piosenkę.",
                                    ],
                                    ("few",): [
                                        "Znaleziono ",
                                        Expression(
                                            VariableRef("arg"),
                                            "integer",
                                            attributes={"source": "%d"},
                                        ),
                                        " piosenki.",
                                    ],
                                    (CatchallKey("other"),): [
                                        "Znaleziono ",
                                        Expression(
                                            VariableRef("arg"),
                                            "integer",
                                            attributes={"source": "%d"},
                                        ),
                                        " piosenek.",
                                    ],
                                },
                            ),
                        ),
                    ],
                ),
            ],
        )

    def test_message_expressions(self):
        src = "Hello, %1$s! You have %2$d new messages."
        msg = android_parse_message(src)
        assert msg == PatternMessage(
            [
                "Hello, ",
                Expression(
                    VariableRef("arg1"), "string", attributes={"source": "%1$s"}
                ),
                "! You have ",
                Expression(
                    VariableRef("arg2"), "integer", attributes={"source": "%2$d"}
                ),
                " new messages.",
            ]
        )
        res = android_serialize_message(msg)
        assert res == src

    def test_message_markup(self):
        src = "Welcome to <b>&foo;</b>&bar;!"
        msg = android_parse_message(src)
        assert msg == PatternMessage(
            [
                "Welcome to ",
                Markup("open", "b"),
                Expression(VariableRef("foo"), "entity"),
                Markup("close", "b"),
                Expression(VariableRef("bar"), "entity"),
                "!",
            ]
        )
        res = android_serialize_message(msg)
        assert res == src

    def test_serialize(self):
        res = android_parse(source)
        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>

            <!--
              Test translation file.
              Any copyright is dedicated to the Public Domain.
              http://creativecommons.org/publicdomain/zero/1.0/
            -->

            <!DOCTYPE resources [
              <!ENTITY foo "Foo">
              <!ENTITY bar "Bar &foo;">
            ]>
            <resources xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">
              <string name="one"></string>
              <string name="two"></string>
              <!-- bar -->
              <string name="three">value</string>
              <!--
                bar

                foo
              -->
              <string name="four">multi-line comment</string>
              <string name="five" translatable="false">@string/three</string>
              <!-- standalone -->

              <string name="welcome">Welcome to <b>&foo;</b>!</string>
              <string name="placeholders">Hello, %1$s! You have %2$d new messages.%%%n</string>
              <string name="real_html">Hello, %1$s! You have <b>%2$d new messages</b>.</string>
              <string name="escaped_html"><![CDATA[Hello, %1$s! You have <b>%2$d new messages</b>.]]></string>
              <string name="protected">Hello, <xliff:g id="user" example="Bob">%1$s</xliff:g>! You have <xliff:g id="count">%2$d</xliff:g> new messages.</string>
              <string name="nested_protections">Welcome to <xliff:g><b><xliff:g>Foo</xliff:g></b>!</xliff:g></string>
              <string name="datetime">Birthday: %1$tm %1$te,%1$tY</string>
              <string name="ws_trimmed"></string>
              <string name="ws_quoted">\\u0020\\u0020\\u0020\\u2008\\n \\u0020\\u0020\\u0020\\u2003</string>
              <string name="ws_escaped">\\u0020\\u0020\\u2008 \\u2003</string>
              <string name="ws_with_entities">one <xliff:g>&foo;</xliff:g><xliff:g> two </xliff:g><xliff:g>&bar;</xliff:g> three</string>
              <string name="ws_with_html">one<b> two </b>three</string>
              <string name="control_chars">\\u0000 \\u0001</string>
              <string name="percent">%%</string>
              <string name="single_quote">They\\'re great</string>
              <string name="double_quotes">They are \\"great\\"</string>
              <string name="both_quotes">They\\'re really \\"great\\"</string>
              <string name="foo"><![CDATA[Foo Bar <a href=\\"foo?id=%s\\">baz</a> is cool]]></string>
              <string name="busy">Sorry, &foo; is &lt;i&gt;not available&lt;/i&gt; just now.</string>
              <string-array name="planets_array">
                <item>Mercury</item>
                <item>Venus</item>
                <item>Earth</item>
                <item>Mars</item>
              </string-array>
              <plurals name="numberOfSongsAvailable">
                <!--
                  As a developer, you should always supply "one" and "other"
                  strings. Your translators will know which strings are actually
                  needed for their language. Always include %d in "one" because
                  translators will need to use %d for languages where "one"
                  doesn't mean 1.
                -->
                <item quantity="one">%d song found.</item>
                <item quantity="other">%d songs found.</item>
              </plurals>
              <plurals name="numberOfSongsAvailable_pl">
                <item quantity="one">Znaleziono %d piosenkę.</item>
                <item quantity="few">Znaleziono %d piosenki.</item>
                <item quantity="other">Znaleziono %d piosenek.</item>
              </plurals>
            </resources>
            """
        )

    def test_trim_comments(self):
        res = android_parse(source)
        ser = "".join(android_serialize(res, trim_comments=True))
        assert "<!--" not in ser

    def test_idempotent(self):
        res1 = android_parse(source)
        src_res = "".join(android_serialize(res1))
        res2 = android_parse(src_res)
        assert res1 == res2

    def test_xliff_xmlns(self):
        exp = Expression(" X ", "foo", {"opt": "OPT"})
        res = Resource(
            Format.android, [Section((), [Entry(("x",), PatternMessage([exp]))])]
        )

        ser = "".join(android_serialize(res, trim_comments=True))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">\\u0020X\\u0020</string>
            </resources>
            """
        )

        exp.attributes["translate"] = "no"
        ser = "".join(android_serialize(res, trim_comments=True))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">
              <string name="x"><xliff:g opt="OPT"> X </xliff:g></string>
            </resources>
            """
        )

    def test_string_cdata_value(self):
        res = Resource(
            Format.android, [Section((), [Entry(("x",), "This & <b>that</b>")])]
        )

        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x"><![CDATA[This & <b>that</b>]]></string>
            </resources>
            """
        )

    def test_cdata_value(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x"><![CDATA[Click <a href="%1$s">here</a>]]></string>
            </resources>
            """
        )
        res = android_parse(src)
        msg = PatternMessage(
            [
                'Click <a href="',
                Expression(
                    arg=VariableRef(name="arg1"),
                    function="string",
                    attributes={"source": "%1$s"},
                ),
                '">here',
                Expression(arg="</a>", function="html"),
            ],
        )
        assert res == Resource(Format.android, [Section((), [Entry(("x",), msg)])])

        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x"><![CDATA[Click <a href=\\"%1$s\\">here</a>]]></string>
            </resources>
            """
        )

        msg_ser = android_serialize_message(msg)
        assert msg_ser == dedent('Click &lt;a href=\\"%1$s\\"&gt;here&lt;/a&gt;')

        msg_ser = android_serialize_message(msg, allow_cdata=True)
        assert msg_ser == dedent('<![CDATA[Click <a href=\\"%1$s\\">here</a>]]>')

    def test_translate_no(self):
        msg = PatternMessage(
            [
                Markup("open", "x", attributes={"translate": "no"}),
                "Foo",
                Markup("close", "x", attributes={"translate": "no"}),
            ]
        )
        res = Resource(Format.android, [Section((), [Entry(("x",), msg)])])

        ser = "".join(android_serialize(res, trim_comments=True))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources xmlns:xliff="urn:oasis:names:tc:xliff:document:1.2">
              <string name="x"><xliff:g>Foo</xliff:g></string>
            </resources>
            """
        )

    def test_spaces(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">One\ttwo\xa0three</string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [Section((), [Entry(("x",), PatternMessage(["One two three"]))])],
        )
        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">One two three</string>
            </resources>
            """
        )

        res = android_parse(src, ascii_spaces=True)
        assert res == Resource(
            Format.android,
            [Section((), [Entry(("x",), PatternMessage(["One two\xa0three"]))])],
        )
        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">One two\\u00a0three</string>
            </resources>
            """
        )

    def test_quotes(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">"hello"</string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [Section((), [Entry(("x",), PatternMessage(["hello"]))])],
        )

        res = android_parse(src, literal_quotes=True)
        assert res == Resource(
            Format.android,
            [Section((), [Entry(("x",), PatternMessage(['"hello"']))])],
        )

    def test_escapes(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">1\\t2\\,3\\'</string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [Section((), [Entry(("x",), PatternMessage(["1\t2,3'"]))])],
        )
        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">1\\t2,3\\'</string>
            </resources>
            """
        )

    def test_newlines(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">&lt;p>One&lt;/p> &lt;p>two &lt;br/>&lt;hr/> three&lt;/p></string>
              <string name="y"><![CDATA[<ul> <li> One </li> <li> two </li> </ul>]]></string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [
                Section(
                    (),
                    [
                        Entry(
                            ("x",),
                            PatternMessage(
                                [
                                    Expression("<p>", "html"),
                                    "One",
                                    Expression("</p>", "html"),
                                    "\n",
                                    Expression("<p>", "html"),
                                    "two ",
                                    Expression("<br/>", "html"),
                                    Expression("<hr/>", "html"),
                                    "\nthree",
                                    Expression("</p>", "html"),
                                ]
                            ),
                        ),
                        Entry(
                            ("y",),
                            PatternMessage(
                                [
                                    Expression("<ul>", "html"),
                                    "\n",
                                    Expression("<li>", "html"),
                                    " One ",
                                    Expression("</li>", "html"),
                                    "\n",
                                    Expression("<li>", "html"),
                                    " two ",
                                    Expression("</li>", "html"),
                                    "\n",
                                    Expression("</ul>", "html"),
                                ]
                            ),
                        ),
                    ],
                )
            ],
        )
        ser = "".join(android_serialize(res))
        assert ser == dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x"><![CDATA[<p>One</p>\\n<p>two <br/><hr/>\\nthree</p>]]></string>
              <string name="y"><![CDATA[<ul>\\n<li> One </li>\\n<li> two </li>\\n</ul>]]></string>
            </resources>
            """
        )

    def test_previous_placeholder(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">Birthday: %1$tm %&lt;te,%&lt;tY</string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [
                Section(
                    (),
                    [
                        Entry(
                            ("x",),
                            PatternMessage(
                                [
                                    "Birthday: ",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$tm"},
                                    ),
                                    " ",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$te"},
                                    ),
                                    ",",
                                    Expression(
                                        VariableRef("arg1"),
                                        function="datetime",
                                        attributes={"source": "%1$tY"},
                                    ),
                                ]
                            ),
                        )
                    ],
                )
            ],
        )
        ser = "".join(android_serialize(res))
        assert ser == src.replace("&lt;", "1$")

    def test_xcode_placeholder(self):
        src = dedent(
            """\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="x">hello %@</string>
            </resources>
            """
        )

        res = android_parse(src)
        assert res == Resource(
            Format.android,
            [
                Section(
                    (),
                    [
                        Entry(
                            ("x",),
                            PatternMessage(
                                [
                                    "hello ",
                                    Expression(
                                        VariableRef("arg"), attributes={"source": "%@"}
                                    ),
                                ]
                            ),
                        )
                    ],
                )
            ],
        )
        ser = "".join(android_serialize(res))
        assert ser == src

    def test_serialize_plural_many_fallback(self):
        arg1 = Expression(VariableRef("arg1"), "integer", attributes={"source": "%1$d"})
        entry = Entry(
            ("trackers_blocked_this_week_uk",),
            SelectMessage(
                declarations={
                    "quantity": Expression(VariableRef("quantity"), "number")
                },
                selectors=(VariableRef("quantity"),),
                variants={
                    ("one",): ["Цього тижня заблоковано ", arg1, " вистежувач"],
                    ("few",): ["Цього тижня заблоковано ", arg1, " вистежувачі"],
                    (CatchallKey("many"),): [
                        "Цього тижня заблоковано ",
                        arg1,
                        " вистежувачів",
                    ],
                },
            ),
        )
        res = Resource(Format.android, [Section((), [entry])])
        ser = "".join(android_serialize(res))
        assert ser == dedent("""\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <plurals name="trackers_blocked_this_week_uk">
                <item quantity="one">Цього тижня заблоковано %1$d вистежувач</item>
                <item quantity="few">Цього тижня заблоковано %1$d вистежувачі</item>
                <item quantity="other">Цього тижня заблоковано %1$d вистежувачів</item>
              </plurals>
            </resources>
            """)

    def test_parse_multi_digit_placeholder(self):
        for n in 1, 2, 23:
            number_string = "".join(str(i) for i in range(1, n + 1))
            placeholder = f"%{number_string}$s"
            assert android_parse_message(placeholder).pattern == [
                Expression(
                    VariableRef(f"arg{number_string}"),
                    function="string",
                    attributes={"source": placeholder},
                )
            ]

    def test_parse_multi_digit_previous_placeholder(self):
        for n in 1, 2, 23:
            number_string = "".join(str(i) for i in range(1, n + 1))
            assert android_parse_message(f"%{number_string}$tm %&lt;te").pattern == [
                Expression(
                    VariableRef(f"arg{number_string}"),
                    function="datetime",
                    attributes={"source": f"%{number_string}$tm"},
                ),
                " ",
                Expression(
                    VariableRef(f"arg{number_string}"),
                    function="datetime",
                    attributes={"source": f"%{number_string}$te"},
                ),
            ]

    def test_unexpected_tail_text_warning_names_preceding_entry(self):
        # A stray trailing quote after an entry should warn with enough
        # context to find it, not just the quote itself.
        source = dedent("""\
            <?xml version="1.0" encoding="utf-8"?>
            <resources>
              <string name="browser_menu_more_settings">More</string>"
            </resources>
            """)
        with self.assertLogs("moz.l10n.formats.android.parse", level="WARNING") as logs:
            res = android_parse(source)
        assert len(logs.output) == 1
        assert "browser_menu_more_settings" in logs.output[0]
        assert "'\"\\n'" in logs.output[0] or '"\\n"' in logs.output[0]
        entries = res.sections[0].entries
        assert len(entries) == 1
        assert entries[0].id == ("browser_menu_more_settings",)
