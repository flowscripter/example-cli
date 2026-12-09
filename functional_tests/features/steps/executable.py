import json
import os
import re
import shutil
import sys
import tempfile
import time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from behave import when, then
from support.subprocess_wrapper import SubprocessWrapper


@when('the executable is launched')
def step_impl(context):
    context.pexpect_wrapper.start('--no-prompt')


@when('the executable is launched with "{args}"')
def step_impl(context, args):
    context.pexpect_wrapper.start('--no-prompt ' + args)


ANSI_ESCAPE = re.compile(r'\x1b\[[0-9;?]*[A-Za-z]')
KEY_DOWN = '\x1b[B'
KEY_ENTER = '\r'
KEY_DELAY_SECONDS = 0.2

# Declining the first-run prompts in a temporary HOME keeps them out of interactive scenarios.
FIRST_RUN_CONFIG = {
    'key-values': {
        'services': {
            '@flowscripter/dynamic-cli-framework/upgrade-service': {'upgrade-status': 'declined'},
            '@flowscripter/dynamic-cli-framework/completion-service': {
                'completion-status': 'declined'
            },
        }
    }
}


def send_key(context, key):
    # each terminal read is decoded as one key, so keys are sent separately
    time.sleep(KEY_DELAY_SECONDS)
    context.pexpect_wrapper.child.send(key)


@when('the executable is launched interactively with "{args}"')
def step_impl(context, args):
    home = tempfile.mkdtemp(prefix='example-cli-home-')
    context.add_cleanup(shutil.rmtree, home, ignore_errors=True)
    with open(os.path.join(home, '.examplecli.json'), 'w') as config:
        json.dump(FIRST_RUN_CONFIG, config)
    context.pexpect_wrapper.start(args, env={**os.environ, 'HOME': home, 'USERPROFILE': home})


@when('the user is asked "{prompt}"')
def step_impl(context, prompt):
    context.pexpect_wrapper.child.expect_exact(prompt)


@when('the user answers "{text}"')
def step_impl(context, text):
    send_key(context, text)
    send_key(context, KEY_ENTER)


@when('the user accepts the default')
def step_impl(context):
    send_key(context, KEY_ENTER)


@when('the user selects "{text}"')
def step_impl(context, text):
    # options are listed one per line after the prompt, the highlighted one prefixed with "> "
    context.pexpect_wrapper.child.expect_exact(text)
    preceding = ANSI_ESCAPE.sub('', context.pexpect_wrapper.child.before).split('\n')[:-1]
    index = len([line for line in preceding if re.match(r'^(> |  )\S', line)])
    for _ in range(index):
        send_key(context, KEY_DOWN)
    send_key(context, KEY_ENTER)


@then('the executable should not have output "{message}"')
def step_impl(context, message):
    found = [line for line in context.pexpect_wrapper.output if message in ANSI_ESCAPE.sub('', line)]
    assert not found, 'expected no "{}" in output, got: {!r}'.format(message, found)


@then('the executable should complete with exit code {code:d}')
def step_impl(context, code):
    context.pexpect_wrapper.expect_eof()
    status = context.pexpect_wrapper.complete()
    assert status == code, 'unexpected exit status: {} (expected {})'.format(status, code)


@then('the executable should have output "{message}"')
def step_impl(context, message):
    context.pexpect_wrapper.expect(message)


@then('the executable should have either output "{message}" or "{alternative}"')
def step_impl(context, message, alternative):
    output = list(context.pexpect_wrapper.output)
    try:
        context.pexpect_wrapper.expect(message)
    except AssertionError:
        context.pexpect_wrapper.output = output
        context.pexpect_wrapper.expect(alternative)


@when('the executable stdout is captured for "{args}"')
def step_impl(context, args):
    wrapper = SubprocessWrapper(os.environ.get('EXECUTABLE'))
    wrapper.run(args)
    context.subprocess_wrapper = wrapper


@when('the executable stdout is captured for "{args}" with timeout {timeout:d}s')
def step_impl(context, args, timeout):
    wrapper = SubprocessWrapper(os.environ.get('EXECUTABLE'))
    wrapper.run(args, timeout=timeout)
    context.subprocess_wrapper = wrapper


@when('the executable stdout is captured for "{args}" with piped stdin')
def step_impl(context, args):
    wrapper = SubprocessWrapper(os.environ.get('EXECUTABLE'))
    wrapper.run(args, stdin_text='')
    context.subprocess_wrapper = wrapper


@when('bash completions are requested for "{line}" at cursor {cursor:d}')
def step_impl(context, line, cursor):
    wrapper = SubprocessWrapper(os.environ.get('EXECUTABLE'))
    wrapper.run('completion:complete bash "{}" {}'.format(line, cursor))
    context.subprocess_wrapper = wrapper


@then('the captured process should complete with exit code {code:d}')
def step_impl(context, code):
    status = context.subprocess_wrapper.returncode
    assert status == code, 'unexpected exit status: {} (expected {})'.format(status, code)


@then('the stdout should contain "{text}"')
def step_impl(context, text):
    text = text.replace('\\n', '\n')
    assert text in context.subprocess_wrapper.stdout, \
        'expected {!r} in stdout {!r}'.format(text, context.subprocess_wrapper.stdout)


@then('the stdout should not contain "{text}"')
def step_impl(context, text):
    text = text.replace('\\n', '\n')
    assert text not in context.subprocess_wrapper.stdout, \
        'expected {!r} not in stdout {!r}'.format(text, context.subprocess_wrapper.stdout)


@then('the stderr should contain "{text}"')
def step_impl(context, text):
    text = text.replace('\\n', '\n')
    assert text in context.subprocess_wrapper.stderr, \
        'expected {!r} in stderr {!r}'.format(text, context.subprocess_wrapper.stderr)


@then('the stdout should be empty')
def step_impl(context):
    assert context.subprocess_wrapper.stdout.strip() == '', \
        'expected empty stdout but got {!r}'.format(context.subprocess_wrapper.stdout)


@then('the stdout should not contain ANSI escape codes')
def step_impl(context):
    assert '\x1b[' not in context.subprocess_wrapper.stdout, \
        'expected no ANSI escape codes in stdout but got {!r}'.format(
            context.subprocess_wrapper.stdout)


@then('the stderr should not contain ANSI escape codes')
def step_impl(context):
    assert '\x1b[' not in context.subprocess_wrapper.stderr, \
        'expected no ANSI escape codes in stderr but got {!r}'.format(
            context.subprocess_wrapper.stderr)


@then('the installed plugin dependencies should not include "{packages}"')
def step_impl(context, packages):
    plugins_node_modules = os.path.expanduser('~/.examplecli/plugins/node_modules')
    found = []
    for package in packages.split(','):
        package = package.strip()
        for root, dirs, _ in os.walk(plugins_node_modules):
            if package in dirs:
                found.append(os.path.join(root, package))
    assert not found, \
        'expected none of the heavy framework dependencies to be installed alongside ' \
        'the plugin, but found: {!r}'.format(found)
